import csv
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import NamedTemporaryFile


BASE = Path(__file__).resolve().parent
DADOS = BASE / "data"
OUTPUT = BASE / "output"


def ler_csv(nome):
    # Ler o cabeçalho para associar cada valor à coluna correspondente.
    with (DADOS / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, strict=True))


def ler_json(nome):
    # Interpretar números decimais sem passar pela representação binária de float.
    with (DADOS / nome).open(encoding="utf-8") as arquivo:
        registros = json.load(arquivo, parse_float=Decimal)
    if not isinstance(registros, list):
        raise ValueError(f"{nome}: esperar uma lista de registros.")
    return registros


def ler_sql():
    # Executar o script original em memória para reproduzir a fonte relacional.
    script = BASE / "scripts" / "init_db.sql"
    with closing(sqlite3.connect(":memory:")) as conexao:
        conexao.row_factory = sqlite3.Row
        conexao.executescript(script.read_text(encoding="utf-8"))
        clientes = [dict(linha) for linha in conexao.execute(
            "SELECT * FROM customers_relational ORDER BY customer_id"
        )]
        pedidos = [dict(linha) for linha in conexao.execute(
            "SELECT * FROM orders_relational ORDER BY order_id"
        )]
    return clientes, pedidos


def inteiro_positivo(valor):
    numero = int(str(valor))
    if numero <= 0:
        raise ValueError(f"Valor inteiro fora do intervalo permitido: {valor!r}")
    return numero


def texto(valor):
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"Texto obrigatório ausente ou inválido: {valor!r}")
    return " ".join(valor.split())


def data_iso(valor):
    return datetime.fromisoformat(valor).isoformat()


def normalizar_cliente(registro):
    # Achatar as preferências do documento e manter vazios os campos ausentes na origem.
    preferencias = registro.get("preferences", {})
    newsletter = preferencias.get("newsletter")
    if newsletter is not None and not isinstance(newsletter, bool):
        raise ValueError("O campo newsletter deve ser booleano.")
    atualizacao = registro.get("updated_at")
    return {
        "customer_id": inteiro_positivo(registro["customer_id"]),
        "name": texto(registro["name"]),
        "email": texto(registro["email"]).lower(),
        "city": texto(registro["city"]),
        "updated_at": "" if atualizacao in (None, "") else data_iso(atualizacao),
        "preferred_channel": preferencias.get("channel", ""),
        "newsletter": "" if newsletter is None else str(newsletter).lower(),
    }


def normalizar_pedido(registro):
    # Converter o preço para Decimal e preservar os centavos na exportação.
    preco = Decimal(str(registro["unit_price"]))
    if not preco.is_finite() or preco < 0 or preco != preco.quantize(Decimal("0.01")):
        raise ValueError(f"Preço unitário inválido: {preco}")
    return {
        "order_id": inteiro_positivo(registro["order_id"]),
        "customer_id": inteiro_positivo(registro["customer_id"]),
        "product": texto(registro["product"]).upper(),
        "qty": inteiro_positivo(registro["qty"]),
        "unit_price": format(preco, ".2f"),
        "order_ts": data_iso(registro["order_ts"]),
    }


def integrar(fontes, chave, normalizar):
    # Indexar pela chave da entidade e conservar as origens de registros equivalentes.
    registros = {}
    origens = {}
    for fonte, arquivo, linhas in fontes:
        inicio = 2 if fonte == "csv" else 1
        for posicao, linha in enumerate(linhas, start=inicio):
            try:
                if not isinstance(linha, dict) or None in linha:
                    raise ValueError("Estrutura de registro inválida.")
                registro = normalizar(linha)
                identificador = registro[chave]
                if identificador in registros and registros[identificador] != registro:
                    anteriores = ", ".join(sorted(origens[identificador]))
                    raise ValueError(f"{chave}={identificador} diverge da origem {anteriores}.")
            except (AttributeError, InvalidOperation, KeyError, TypeError, ValueError) as erro:
                raise ValueError(f"{arquivo}, registro {posicao}: {erro}") from erro
            registros[identificador] = registro
            origens.setdefault(identificador, set()).add(fonte)

    return [
        dict(registros[identificador], source="|".join(sorted(origens[identificador])))
        for identificador in sorted(registros)
    ]


def gravar_csv(nome, campos, registros):
    # Substituir a saída completa para impedir acúmulo em reexecuções.
    destino = OUTPUT / nome
    arquivo = NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=OUTPUT, delete=False
    )
    temporario = Path(arquivo.name)
    try:
        with arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=campos)
            escritor.writeheader()
            escritor.writerows(registros)
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def executar():
    clientes_sql, pedidos_sql = ler_sql()
    clientes = integrar([
        ("csv", "customers.csv", ler_csv("customers.csv")),
        ("nosql", "nosql_customers.json", ler_json("nosql_customers.json")),
        ("sql", "customers_relational", clientes_sql),
    ], "customer_id", normalizar_cliente)
    pedidos = integrar([
        ("csv", "orders.csv", ler_csv("orders.csv")),
        ("api", "api_orders.json", ler_json("api_orders.json")),
        ("sql", "orders_relational", pedidos_sql),
    ], "order_id", normalizar_pedido)

    # Verificar o vínculo entre pedidos e clientes antes de gravar as saídas.
    ids_clientes = {cliente["customer_id"] for cliente in clientes}
    for pedido in pedidos:
        if pedido["customer_id"] not in ids_clientes:
            raise ValueError(
                f"Pedido {pedido['order_id']} ({pedido['source']}): "
                f"cliente {pedido['customer_id']} ausente."
            )

    OUTPUT.mkdir(exist_ok=True)
    gravar_csv("customers_integrated.csv", (
        "customer_id", "name", "email", "city", "updated_at",
        "preferred_channel", "newsletter", "source",
    ), clientes)
    gravar_csv("orders_integrated.csv", (
        "order_id", "customer_id", "product", "qty", "unit_price", "order_ts", "source",
    ), pedidos)
    print(f"Clientes integrados: {len(clientes)}. Pedidos integrados: {len(pedidos)}.")


if __name__ == "__main__":
    try:
        executar()
    except (OSError, csv.Error, sqlite3.Error, ValueError) as erro:
        raise SystemExit(f"Falha na ingestão: {erro}") from erro
