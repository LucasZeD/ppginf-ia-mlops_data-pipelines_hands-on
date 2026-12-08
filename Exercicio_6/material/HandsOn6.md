# Exercício 6 – Automação e Orquestração de um Pipeline

Arquivos: `data/events.csv` e `data/customers.csv`.

A empresa deseja automatizar um pipeline que receba eventos de consumo, valide os dados, gere features por cliente, detecte comportamentos anômalos e registre o resultado da execução. O fluxo deve ser reprodutível e preparado para ser orquestrado.

## Competências avaliadas

- Projetar etapas independentes de um pipeline.
- Implementar validações antes de transformar dados.
- Criar features para consumo por modelos de IA.
- Aplicar detecção de anomalias de forma automatizada.
- Registrar métricas de execução e status.
- Orquestrar o pipeline com retries e dependências explícitas.
- Identificar onde IA generativa poderia apoiar documentação, descoberta e manutenção.

## 2. Enunciado

1. Validar event_id, amount e campos essenciais.
2. Integrar eventos e clientes.
3. Gerar por customer_id: total_spend, avg_spend, transactions e max_spend.
4. Aplicar Isolation Forest para detectar clientes potencialmente anômalos.
5. Gerar customer_features.csv, anomalies.csv e run_manifest.json.
6. Criar um fluxo Prefect com as etapas de validação e transformação.
7. Configurar retry para a etapa de validação.
8. Explicar como uma LLM poderia ser incorporada sem permitir que sua saída altere dados de produção sem validação.

## Perguntas

9. Qual a diferença entre automação e orquestração?
10. Por que validação deve ocorrer antes da feature engineering?
11. Como parametrizar data de execução e caminhos sem alterar o código?
12. Que métricas de observabilidade você registraria?
13. Quais usos de IA generativa são seguros e úteis nesse pipeline?
