<p align="center">
  <a href="#percurso">Percurso</a>
   · 
  <a href="#como-rodar">Como rodar</a>
   · 
  <a href="#mapa-do-repositório">Mapa</a>
</p>

<h1 align="center">Pipeline de Dados</h1>

<p align="center">
  Repositório da disciplina na pós em Engenharia de IA e MLOps.<br>
  Exercícios, scripts e relatórios da disciplina.
</p>

<p align="center">
  <img alt="Python 3.14" src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white">
  <img alt="pandas" src="https://img.shields.io/badge/pandas-análise-150458?logo=pandas&logoColor=white">
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-transformação-F7931E?logo=scikitlearn&logoColor=white">
</p>

```mermaid
flowchart LR
  A["Aula 1<br/>Arquitetura"] --> B["Aula 2<br/>Ingestão"]
  B --> C["Aula 3<br/>Transformação<br/>e armazenamento"]
  C --> D["Aula 5<br/>Feature engineering"]
  D --> E["Feature store"]
```

## Percurso

Os exercícios 1, 2, 4, 5 e 6 foram entregues. O Exercício 3 está pendente, aguardando o enunciado.

| Aula | Tema | Material | Entrega |
| --- | --- | --- | --- |
| 1 | Arquiteturas e fundamentos | [Pasta](Exercicio_1/) | [Entregue](Exercicio_1/LucasZegrineDuarte_Exercicio_1-Arquiteturas_e_fundamentos_de_pipelines_de_dados.docx) |
| 2 | Ingestão e integração | [Instruções](Exercicio_2/README.md) | [Entregue](Exercicio_2/Relatorio_Exercicio_2.pdf) |
| 3 | Transformação e armazenamento | [Pasta](Exercicio_3/) | Pendente, aguardando enunciado |
| 4 | Qualidade dos dados | [Pasta](Exercicio_4/) | [Entregue](Exercicio_4/Relatorio_Exercicio_4.pdf) |
| 5 | Feature engineering e feature stores | [Questões](Exercicio_5/readme.md) · [Enunciado](Exercicio_5/Enunciado.docx) | [Entregue](Exercicio_5/Relatorio_Exercicio_5.pdf) |
| 6 | Automação e orquestração de pipelines | [Pasta](Exercicio_6/) | [Entregue](Exercicio_6/Relatorio_Exercicio_6.pdf) |

## Como rodar

Execute o Exercício 2 a partir da raiz do repositório. Para os exercícios 4, 5 e 6, abra a pasta do exercício e prepare o ambiente uma vez:

```sh
python -m venv .venv
```

Ative o ambiente com `.\.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux e no macOS. Em seguida, instale as dependências:

```sh
python -m pip install -r requirements.txt
```

### Exercício 1 — Arquiteturas e fundamentos

Abrir a [resolução em Word](Exercicio_1/LucasZegrineDuarte_Exercicio_1-Arquiteturas_e_fundamentos_de_pipelines_de_dados.docx). A atividade é teórica.

### Exercício 2 — Ingestão e integração

Usar Python 3.10 ou superior. O script usa a biblioteca padrão e grava os CSVs em `Exercicio_2/output/`.

```sh
python Exercicio_2/ingestao.py
```

### Exercício 3 — Transformação e armazenamento

Pendente, aguardando o enunciado.

### Exercício 4 — Qualidade dos dados

```sh
python qualidade.py --referencia 2026-12-07
```

Com o lote fornecido, o código de saída 2 indica o bloqueio esperado por violações críticas. Consultar os diagnósticos em `output/`.

### Exercício 5 — Feature Engineering e Feature Store

```sh
python feature_engineering.py
```

O script executa as seis questões e grava os CSVs em `output/`.

### Exercício 6 — Automação e orquestração

```sh
python pipeline.py --run-date 2026-12-07
```

O Prefect orquestra a execução. Os CSVs e o manifesto da execução ficam em `output/`.

Para recompilar os relatórios dos exercícios 2, 4, 5 e 6, executar `latexmk -pdf relatorio.tex` na pasta `latex/` do exercício. Os PDFs de entrega estão vinculados no [Percurso](#percurso).

## Mapa do repositório

```text
.
├── Exercicio_1/  Resolução em Word
├── Exercicio_2/  ingestao.py, dados e relatório
├── Exercicio_3/  Aguardando enunciado
├── Exercicio_4/  qualidade.py, contrato de dados e relatório
├── Exercicio_5/  feature_engineering.py, dados e relatório
└── Exercicio_6/  pipeline.py, dados e relatório
```

<p align="center">
  Lucas Zegrine Duarte
</p>
