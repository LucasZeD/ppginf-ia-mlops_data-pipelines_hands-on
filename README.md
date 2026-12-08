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

O percurso sai da arquitetura do pipeline, passa por ingestão e armazenamento, e chega na construção das variáveis que um modelo consegue usar. O [Exercício 2](#exercício-2) integra clientes e pedidos. O [Exercício 5](#exercício-5) reúne seis questões sobre feature engineering.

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
| 5 | Feature engineering e feature stores | [Enunciado](Exercicio_5/Enunciado.docx) | [Entregue](Exercicio_5/Relatorio_Exercicio_5.pdf) |
| 6 | Automação e orquestração de pipelines | [Pasta](Exercicio_6/) | [Entregue](Exercicio_6/Relatorio_Exercicio_6.pdf) |

<details>
<summary><b>Aula 1 · Arquiteturas e fundamentos de pipelines de dados</b></summary>

<br>

O ponto de partida: o que compõe um pipeline, de onde o dado entra e como as etapas se encadeiam antes de qualquer modelo.

- [Resolução entregue](Exercicio_1/LucasZegrineDuarte_Exercicio_1-Arquiteturas_e_fundamentos_de_pipelines_de_dados.docx).

</details>

<details>
<summary><b>Aula 2 · Ingestão e integração de dados</b></summary>

<br>

Como o dado chega e como fontes diferentes passam a conviver no mesmo fluxo.

- [Resolução e instruções](Exercicio_2/README.md)

</details>

<details>
<summary><b>Aula 3 · Transformação e armazenamento de dados</b></summary>

<br>

A etapa em que o dado bruto vira um conjunto consultável, com forma e lugar definidos.

- Exercício pendente, aguardando o enunciado.

</details>

<details>
<summary><b>Aula 5 · Feature engineering e feature stores</b></summary>

<br>

Criar, reescalar, selecionar e publicar variáveis para o modelo. A entrega correspondente está na seção seguinte.

- [Enunciado](Exercicio_5/Enunciado.docx)
- [Base de transações](Exercicio_5/data/transacoes_bancarias.csv)

</details>

## Exercício 2

Executar a partir da raiz do repositório com Python 3.10 ou superior.

```sh
python Exercicio_2/ingestao.py
```

O pipeline integra CSV, JSON e SQLite em memória e grava 10 clientes e 13 pedidos em [`Exercicio_2/output/`](Exercicio_2/output/). Os campos opcionais ficam vazios quando a fonte não os fornece.

[Relatório PDF](Exercicio_2/Relatorio_Exercicio_2.pdf) · [Fonte LaTeX](Exercicio_2/latex/relatorio.tex) · [Respostas do exercício](Exercicio_2/README.md)

Para recompilar, executar `latexmk -pdf relatorio.tex` em `Exercicio_2/latex/`. Copiar o PDF gerado para `Exercicio_2/Relatorio_Exercicio_2.pdf`.

## Exercício 5

Feature engineering aplicado a tabelas pequenas e a uma base de 1.000 transações bancárias. O script `Exercicio_5/feature_engineering.py` executa as seis questões e grava os CSVs em `Exercicio_5/output/`.

[Relatório PDF](Exercicio_5/Relatorio_Exercicio_5.pdf) · [LaTeX](Exercicio_5/latex/relatorio.tex) · [Enunciado](Exercicio_5/Enunciado.docx)

<details>
<summary><b>Questão 1 · One-hot encoding</b>  ·</summary>

<br>

A coluna `Produto` (Eletrônicos, Roupas, Eletrodomésticos, Livros) vira uma coluna binária por categoria, com `pandas.get_dummies`.

</details>

<details>
<summary><b>Questão 2 · Seleção de features</b>  ·</summary>

<br>

`SelectKBest` com `f_regression` escolhe as duas variáveis mais associadas ao preço do imóvel. Tamanho e quartos entram. As dummies de localização ficam de fora. O maior F é o de Tamanho (54,56).

</details>

<details>
<summary><b>Questão 3 · Min-Max e Z-score</b>  ·</summary>

<br>

Notas de Matemática e Português, em escalas diferentes, passam por `MinMaxScaler` e `StandardScaler`.

| Variável   | Mínimo | Máximo | Média | Desvio |
| ----------- | ------: | ------: | -----: | -----: |
| Matemática |      78 |      96 |   87,8 |   6,14 |
| Português  |       5 |       9 |    7,0 |   1,41 |

No Min-Max as duas ficam em \[0, 1\]. No Z-score, média 0 e desvio 1.

</details>

<details>
<summary><b>Questão 4 · Features polinomiais</b>  ·</summary>

<br>

`PolynomialFeatures` de grau 2 gera quadrados e produtos entre notas e satisfação. Na primeira linha, 8 × 4 = 32 e 7 × 4 = 28.

</details>

<details>
<summary><b>Questão 5 · Transformação linear</b>  ·</summary>

<br>

A regressão linear simples estima o número de compras a partir da idade. A correlação de Pearson entre as duas colunas originais é **0,729**.

</details>

<details>
<summary><b>Questão 6 · Transações bancárias</b>  ·</summary>

<br>

Base [`transacoes_bancarias.csv`](Exercicio_5/data/transacoes_bancarias.csv): data, produto, valor, cliente, idade, sexo e estado. Mil compras.

- **Sexo e produto.** Qui-quadrado 12,13, 19 graus de liberdade, p = 0,880, V de Cramér **0,110**. A associação é fraca.
- **Dia da semana.** Sábado concentra 163 compras (16,3%). Segunda-feira tem o menor volume, 110.
- **Valor por estado.** Min-Max dentro de cada UF. Nos 27 estados o valor normalizado vai de 0 a 1.

</details>

## Como rodar

Os comandos de cada exercício partem da raiz do repositório.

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
cd Exercicio_4
python -m venv .venv
```

Ativar o ambiente com `.\.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` no Linux e no macOS. Depois, executar:

```sh
python -m pip install -r requirements.txt
python qualidade.py --referencia 2026-12-07
```

Com o lote fornecido, o código de saída 2 indica o bloqueio esperado por violações críticas. Consultar os diagnósticos em `output/`.

### Exercício 5 — Feature Engineering e Feature Store

```sh
cd Exercicio_5
python -m venv .venv
```

Ativar o ambiente com o comando indicado no Exercício 4. Depois, executar:

```sh
python -m pip install -r requirements.txt
python feature_engineering.py
```

O script executa as seis questões e grava os CSVs em `output/`.

### Exercício 6 — Automação e orquestração

```sh
cd Exercicio_6
python -m venv .venv
```

Ativar o ambiente com o comando indicado no Exercício 4. Depois, executar:

```sh
python -m pip install -r requirements.txt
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
