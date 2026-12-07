import argparse
import csv
import json
import math
import time
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from prefect import flow, get_run_logger, task
from sklearn.ensemble import IsolationForest

BASE = Path(__file__).resolve().parent
FEATURES = ("total_spend", "avg_spend", "transactions", "max_spend")
CONTAMINATION = 0.2
SEED = 42


def read_rows(path, required):
    # Conferir o cabeçalho e a largura das linhas antes de interpretar os valores.
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        header = reader.fieldnames or []
        if len(header) != len(set(header)) or not set(required).issubset(header):
            raise ValueError(f"{path.name}: cabeçalho inválido. Exigir {', '.join(required)}.")
        rows = []
        for row in reader:
            if None in row or None in row.values() or any(not row[key].strip() for key in required):
                raise ValueError(f"{path.name}, linha {reader.line_num}: campo ausente ou linha irregular.")
            rows.append((reader.line_num, {key: row[key].strip() for key in required}))
    if not rows:
        raise ValueError(f"{path.name}: arquivo sem registros.")
    return rows


@task(name="validar", retries=2, retry_delay_seconds=2)
def validate(events_path, customers_path):
    # Indexar o cadastro pela chave única para preservar a cardinalidade da integração.
    customers = {}
    for line, row in read_rows(customers_path, ("customer_id", "segment", "state")):
        key = row["customer_id"]
        if key in customers:
            raise ValueError(f"{customers_path.name}, linha {line}: customer_id duplicado ({key}).")
        customers[key] = row

    events = []
    seen = set()
    columns = ("event_id", "customer_id", "event_ts", "amount", "channel")
    for line, row in read_rows(events_path, columns):
        # Validar a identidade do evento, a referência ao cadastro e o formato dos campos.
        origin = f"{events_path.name}, linha {line}"
        key = row["event_id"]
        if key in seen:
            raise ValueError(f"{origin}: event_id duplicado ({key}).")
        if row["customer_id"] not in customers:
            raise ValueError(f"{origin}: customer_id sem cadastro ({row['customer_id']}).")
        if len(row["event_ts"]) <= 10:
            raise ValueError(f"{origin}: event_ts deve conter data e hora.")
        try:
            datetime.fromisoformat(row["event_ts"])
            amount = float(row["amount"])
        except ValueError as error:
            raise ValueError(f"{origin}: event_ts ou amount inválido.") from error
        if not math.isfinite(amount) or amount < 0:
            raise ValueError(f"{origin}: amount deve ser finito e não negativo.")
        seen.add(key)
        row["amount"] = amount
        events.append(row)
    get_run_logger().info("Validação: %d eventos e %d clientes.", len(events), len(customers))
    return events, customers


@task(name="integrar")
def integrate(validated):
    # Associar cada evento ao cadastro correspondente para obter uma linha por transação.
    events, customers = validated
    return [{**event, **customers[event["customer_id"]]} for event in events]


@task(name="gerar-features")
def build_features(joined):
    # Agrupar as transações por cliente e calcular as quatro medidas sobre o mesmo conjunto.
    amounts = defaultdict(list)
    for row in joined:
        amounts[row["customer_id"]].append(row["amount"])

    features = []
    for customer_id, values in sorted(amounts.items()):
        total = math.fsum(values)
        count = len(values)
        features.append({
            "customer_id": customer_id,
            "total_spend": total,
            "avg_spend": total / count,
            "transactions": count,
            "max_spend": max(values),
        })
    get_run_logger().info("Features: %d linhas.", len(features))
    return features


@task(name="detectar-anomalias")
def detect_anomalies(features):
    # Excluir identificadores do modelo e fixar a semente para repetir o ajuste.
    matrix = [[row[key] for key in FEATURES] for row in features]
    model = IsolationForest(contamination=CONTAMINATION, random_state=SEED)
    labels = model.fit_predict(matrix)
    scores = model.decision_function(matrix)
    # Publicar somente os clientes sinalizados e manter o escore para interpretação.
    anomalies = [
        {**row, "anomaly_score": float(score)}
        for row, label, score in zip(features, labels, scores, strict=True)
        if label == -1
    ]
    get_run_logger().info("Isolation Forest: %d clientes sinalizados.", len(anomalies))
    return anomalies


def write_manifest(output, manifest):
    # Substituir o manifesto por inteiro para evitar a leitura de um JSON incompleto.
    with TemporaryDirectory(dir=output) as staging:
        path = Path(staging) / "run_manifest.json"
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        path.replace(output / path.name)


@task(name="gravar-resultados")
def write_results(output, features, anomalies):
    # Preparar os dois CSVs antes de publicá-los e preservar o cabeçalho de resultados vazios.
    fields = ("customer_id", *FEATURES)
    with TemporaryDirectory(dir=output) as staging:
        files = (
            ("customer_features.csv", fields, features),
            ("anomalies.csv", (*fields, "anomaly_score"), anomalies),
        )
        for name, columns, rows in files:
            with (Path(staging) / name).open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=columns)
                writer.writeheader()
                writer.writerows(rows)
        for name, _, _ in files:
            (Path(staging) / name).replace(output / name)


@flow(name="pipeline-de-consumo")
def run_pipeline(events_path: Path, customers_path: Path, output: Path, run_date: date):
    # Registrar a data de referência separadamente dos horários reais da execução.
    output.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    manifest = {
        "status": "running",
        "run_date": run_date.isoformat(),
        "started_at": datetime.now(timezone.utc).isoformat(),
        "inputs": {"events": events_path.as_posix(), "customers": customers_path.as_posix()},
        "model": {"name": "IsolationForest", "contamination": CONTAMINATION, "random_state": SEED},
        "metrics": {},
        "outputs": [],
    }
    write_manifest(output, manifest)

    # Encadear as tarefas pelo retorno da etapa anterior e registrar o ponto de falha.
    metrics = manifest["metrics"]
    stage = "validar"
    try:
        validated = validate(events_path, customers_path)
        metrics.update(events=len(validated[0]), customers=len(validated[1]))
        stage = "integrar"
        joined = integrate(validated)
        metrics["joined_events"] = len(joined)
        stage = "gerar-features"
        features = build_features(joined)
        metrics["feature_rows"] = len(features)
        stage = "detectar-anomalias"
        anomalies = detect_anomalies(features)
        metrics.update(anomalies=len(anomalies), anomaly_rate=len(anomalies) / len(features))
        stage = "gravar-resultados"
        write_results(output, features, anomalies)
        manifest.update(status="success", outputs=["customer_features.csv", "anomalies.csv"])
    except Exception as error:
        manifest.update(status="failed", failed_stage=stage, error=str(error))
        raise
    finally:
        # Registrar a duração mesmo quando uma tarefa esgotar as tentativas.
        manifest["finished_at"] = datetime.now(timezone.utc).isoformat()
        manifest["duration_seconds"] = round(time.perf_counter() - started, 3)
        write_manifest(output, manifest)


def main():
    # Parametrizar a origem, o destino e a referência para repetir a execução pelo terminal.
    parser = argparse.ArgumentParser(description="Executar o pipeline de eventos de consumo.")
    parser.add_argument("--events", type=Path, default=BASE / "data/events.csv")
    parser.add_argument("--customers", type=Path, default=BASE / "data/customers.csv")
    parser.add_argument("--output", type=Path, default=BASE / "output")
    parser.add_argument("--run-date", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    run_pipeline(args.events, args.customers, args.output, args.run_date)


if __name__ == "__main__":
    main()