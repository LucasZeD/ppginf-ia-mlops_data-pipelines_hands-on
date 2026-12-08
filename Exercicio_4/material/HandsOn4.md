# Exercício 4 – Implementação da Qualidade dos Dados

Arquivos: `data/customers_quality.csv` e `data/data_contract.yaml`.

## Enunciado

1. Leia customers_quality.csv.
2. Implemente as regras presentes em data_contract.yaml.
3. Produza quality_report.json com status PASS/FAIL e contagem por regra.
4. Produza quality_errors.csv com linha, regra e detalhe.
5. Produza quarantine_duplicates.csv para registros que violem unicidade.
6. Defina um critério de bloqueio: se houver falhas críticas, o lote não pode ser promovido.
7. Explique como schema validation, schema evolution e schema drift seriam tratados em produção.
