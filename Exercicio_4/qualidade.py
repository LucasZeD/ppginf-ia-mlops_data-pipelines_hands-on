import argparse
import csv
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

import yaml


BASE = Path(__file__).resolve().parent
RESTRICOES = {
    "integer": {"min", "max"},
    "string": {"min_length", "regex", "allowed"},
    "date": set(),
}
CRITICAS = {"schema", "nullable", "type", "is unique"}


def ler_regras(caminho):
    # Carregar o contrato como dados e reconhecer somente as expressões implementadas.
    contrato = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    colunas = contrato["columns"]
    regras = []
    for campo, config in colunas.items():
        tipo = config["type"]
        if tipo not in RESTRICOES or set(config) - {"nullable", "type"} - RESTRICOES[tipo]:
            raise ValueError(f"Configuração não suportada para {campo}")
        for teste in config:
            if teste != "nullable" or not config[teste]:
                regras.append((f"{campo}.{teste}", campo, teste))

    for regra in contrato["quality_rules"]:
        campo, _, teste = regra["expression"].partition(" ")
        if (
            campo not in colunas
            or teste not in {"<= today", "is unique"}
            or (teste == "<= today" and colunas[campo]["type"] != "date")
            or (teste == "is unique" and campo not in contrato["keys"])
        ):
            raise ValueError(f"Expressão não suportada: {regra['expression']}")
        regras.append((regra["name"], campo, teste))
    return contrato, regras


def converter(valor, tipo):
    # Converter apenas formatos explícitos para comparar valores do mesmo tipo.
    if tipo == "integer":
        if re.fullmatch(r"[+-]?[0-9]+", valor):
            return int(valor)
        raise ValueError("inteiro inválido")
    if tipo == "date":
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
            return date.fromisoformat(valor)
        raise ValueError("data fora do formato AAAA-MM-DD")
    return valor


def ler_lote(caminho, colunas, registrar):
    # Guardar a linha inicial do registro para rastrear inclusive campos com quebra de linha.
    registros = []
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.reader(arquivo, strict=True)
        cabecalho = next(leitor, [])
        if len(cabecalho) != len(colunas) or set(cabecalho) != set(colunas):
            registrar(1, "schema", "Colunas ausentes, inesperadas ou repetidas no cabeçalho")
            return registros, 0
        total = 0
        while True:
            linha = leitor.line_num + 1
            try:
                valores = next(leitor)
            except StopIteration:
                break
            except csv.Error as erro:
                registrar(linha, "schema", f"CSV inválido: {erro}")
                return registros, total + 1
            total += 1
            if len(valores) != len(cabecalho):
                registrar(linha, "schema", f"Esperar {len(cabecalho)} campos. Encontrar {len(valores)}.")
                continue
            registros.append((linha, dict(zip(cabecalho, valores))))
    return registros, total


def validar(entrada, contrato, regras, referencia):
    colunas = contrato["columns"]
    erros = []
    duplicados = []
    contagem = dict.fromkeys(["schema", *(nome for nome, _, _ in regras)], 0)

    def registrar(linha, regra, detalhe):
        contagem[regra] += 1
        erros.append({"linha": linha, "regra": regra, "detalhe": detalhe})

    registros, total = ler_lote(entrada, colunas, registrar)
    tipados = {}
    for linha, registro in registros:
        valores = {}
        # Registrar a causa primária antes de avaliar as restrições dependentes do tipo.
        for campo, config in colunas.items():
            bruto = registro[campo].strip()
            if not bruto:
                if not config["nullable"]:
                    registrar(linha, f"{campo}.nullable", "Valor obrigatório ausente")
                continue
            try:
                valores[campo] = converter(bruto, config["type"])
            except ValueError:
                registrar(linha, f"{campo}.type", f"{bruto!r} não representa {config['type']}")
        tipados[linha] = valores

    # Contar as chaves válidas antes de verificar a unicidade de cada ocorrência.
    frequencias = {
        campo: Counter(valores[campo] for valores in tipados.values() if campo in valores)
        for _, campo, teste in regras if teste == "is unique"
    }
    for linha, registro in registros:
        valores = tipados[linha]
        em_quarentena = False
        for nome, campo, teste in regras:
            if campo not in valores or teste in {"type", "nullable"}:
                continue
            valor = valores[campo]
            limite = colunas[campo].get(teste)
            if teste == "min" and valor < limite:
                registrar(linha, nome, f"{valor} abaixo do mínimo {limite}")
            elif teste == "max" and valor > limite:
                registrar(linha, nome, f"{valor} acima do máximo {limite}")
            elif teste == "min_length" and len(valor) < limite:
                registrar(linha, nome, f"Comprimento {len(valor)} menor que {limite}")
            elif teste == "regex" and not re.fullmatch(limite, valor):
                registrar(linha, nome, f"{valor!r} fora do padrão")
            elif teste == "allowed" and valor not in limite:
                registrar(linha, nome, f"{valor!r} fora da lista de valores permitidos")
            elif teste == "<= today" and valor > referencia:
                registrar(linha, nome, f"{valor} posterior a {referencia}")
            elif teste == "is unique" and frequencias[campo][valor] > 1:
                registrar(linha, nome, f"{campo}={valor} ocorre {frequencias[campo][valor]} vezes")
                em_quarentena = True
        if em_quarentena:
            duplicados.append({"linha": linha, **registro})

    # Separar a avaliação de qualidade da autorização de promoção do lote.
    nomes_criticos = {"schema"} | {nome for nome, _, teste in regras if teste in CRITICAS}
    falhas_criticas = sum(contagem[nome] for nome in nomes_criticos)
    relatorio = {
        "dataset": contrato["dataset"],
        "contract_version": contrato["version"],
        "reference_date": referencia.isoformat(),
        "rows_read": total,
        "status": "FAIL" if erros else "PASS",
        "error_count": len(erros),
        "critical_error_count": falhas_criticas,
        "promotion_allowed": falhas_criticas == 0,
        "quarantine_count": len(duplicados),
        "rules": {
            nome: {
                "status": "FAIL" if falhas else "PASS",
                "count": falhas,
                "critical": nome in nomes_criticos,
            }
            for nome, falhas in contagem.items()
        },
    }
    return relatorio, sorted(erros, key=lambda erro: erro["linha"]), duplicados


def gravar_csv(caminho, campos, registros):
    with caminho.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(registros)


def main():
    argumentos = argparse.ArgumentParser(description="Validar um lote de clientes pelo contrato YAML.")
    argumentos.add_argument("--entrada", type=Path, default=BASE / "data/customers_quality.csv")
    argumentos.add_argument("--contrato", type=Path, default=BASE / "data/data_contract.yaml")
    argumentos.add_argument("--saida", type=Path, default=BASE / "output")
    argumentos.add_argument("--referencia", type=date.fromisoformat, default=date.today())
    opcoes = argumentos.parse_args()

    contrato, regras = ler_regras(opcoes.contrato)
    relatorio, erros, duplicados = validar(opcoes.entrada, contrato, regras, opcoes.referencia)
    # Gravar as evidências antes de retornar o código de bloqueio ao orquestrador.
    opcoes.saida.mkdir(parents=True, exist_ok=True)
    gravar_csv(opcoes.saida / "quality_errors.csv", ["linha", "regra", "detalhe"], erros)
    gravar_csv(opcoes.saida / "quarantine_duplicates.csv", ["linha", *contrato["columns"]], duplicados)
    (opcoes.saida / "quality_report.json").write_text(
        json.dumps(relatorio, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Contrato: {relatorio['dataset']} v{relatorio['contract_version']}")
    print(f"Data de referência: {relatorio['reference_date']}")
    print(f"Registros lidos: {relatorio['rows_read']}")
    print(f"Qualidade: {relatorio['status']} | Falhas: {len(erros)} | Críticas: {relatorio['critical_error_count']}")
    print(f"Registros em quarentena: {len(duplicados)}")
    print("Promoção: " + ("permitida" if relatorio["promotion_allowed"] else "bloqueada"))
    return 0 if relatorio["promotion_allowed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
