# Exercício 2 – Ingestão e integração de dados

Arquivos: `dados/` (customers.csv, orders.csv, api_orders.json, nosql_customers.json) e `scripts/init_db.sql`. Saída esperada na pasta `saida/`.

## 1. Contexto e objetivo

Competências avaliadas

- Escolher estratégias de ingestão conforme a natureza da fonte.
- Normalizar estruturas heterogêneas sem perder a origem do dado.
- Distinguir carga completa de carga incremental.
- Preservar metadados de origem e preparar dados para etapas posteriores do pipeline.
- Implementar uma solução reprodutível em Python.

## 2. Enunciado

Implemente um pipeline de ingestão e integração. O pipeline deve ler todos os arquivos da pasta dados, integrar clientes e pedidos e gerar uma saída padronizada na pasta saida.

- Ingerir customers.csv e api_orders.json.
- Integrar os clientes de customers.csv com nosql_customers.json.
- Executar a carga da fonte relacional a partir de scripts/init_db.sql ou reproduzir seus registros em uma estrutura local equivalente.
- Padronizar nomes de campos, tipos, datas, valores monetários e texto de produto.
- Adicionar o atributo source aos pedidos para rastrear a origem.
- Garantir que o pipeline possa ser executado novamente sem gerar registros duplicados.
- Gerar orders_integrated.csv e customers_integrated.csv.

Perguntas

1. Qual fonte representa melhor uma carga incremental? Justifique.
2. Quais diferenças estruturais existem entre CSV, JSON e dados relacionais?
3. Como você controlaria duplicidade e idempotência?
4. Que metadados deveriam acompanhar cada lote de ingestão?

## 3. Critérios de aceitação

- 14 pedidos integrados: 8 CSV + 3 API + 2 SQL + 1 registro adicional caso a implementação relacional seja considerada separadamente; a solução pode manter o conjunto de fontes explicitamente identificável.
- 10 clientes ou mais, preservando origem quando aplicável.
- Datas em formato ISO e valores monetários numéricos.
- Nenhuma perda silenciosa de registros: erros devem ser registrados ou rejeitados explicitamente.
