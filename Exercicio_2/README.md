# Exercício 2 Ingestão e integração de dados

## Reprodução

Executar `python ingestao.py` a partir da pasta `Exercicio_2`. Utilizar
Python 3.10 ou superior e apenas módulos da biblioteca padrão. Ler as
entradas na pasta `data/` e executar `scripts/init_db.sql` em SQLite
em memória. Consultar os arquivos `customers_integrated.csv` e
`orders_integrated.csv` na pasta `output/`.

Conferir 10 clientes (6 CSV, 2 NoSQL e 2 SQL) e 13 pedidos (8 CSV, 3 API
e 2 SQL). O 14º pedido citado no enunciado depende de um registro relacional
adicional. O script SQL fornecido contém dois pedidos, já contabilizados.

## Respostas

1. **Carga incremental.** Utilizar a API de pedidos como candidata quando
   oferecer cursor de alterações ou filtro por data de atualização. Persistir
   o último cursor após gravar o lote com sucesso. Para uma API com filtro
   temporal, reconsultar uma janela de sobreposição e deduplicar por
   `order_id` para absorver atrasos e empates. Executar carga completa neste
   exercício, pois o JSON fornecido representa um arquivo estático.
2. **Estrutura das fontes.** Ler o CSV como tabela plana, com colunas
   indicadas no cabeçalho e valores inicialmente textuais. Interpretar o
   JSON como uma estrutura com objetos, listas e valores tipados, como
   `preferences.newsletter`. Consultar a fonte relacional por SQL, com
   tabelas, tipos declarados e chaves primárias definidos no esquema.
3. **Duplicidade e idempotência.** Normalizar os campos antes de comparar
   registros por `customer_id` ou `order_id`. Consolidar repetições
   equivalentes e reunir suas origens no campo `source`. Rejeitar chaves com
   valores divergentes e informar a origem do conflito. Ordenar pela chave
   e substituir os arquivos de saída após a validação do lote para manter
   o mesmo resultado em reexecuções com as mesmas entradas.
4. **Metadados por lote.** Registrar identificador do lote, origem e arquivo,
   tabela ou endpoint de extração, horários de início e término em UTC,
   versão do esquema e do pipeline, tipo de carga, cursor ou intervalo
   consultado, contagens de leitura, aceitação, duplicidade e rejeição,
   diagnóstico de falhas e status final. Registrar também o hash dos arquivos
   de entrada, quando disponíveis, para identificar o conteúdo processado.
