# Exercício 5 — Feature Engineering e Feature Store

Na pasta do exercício, criar o ambiente e executar as seis questões no PowerShell.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe feature_engineering.py
~~~

O script executa as seis questões em sequência. A questão 6 lê
data/transacoes_bancarias.csv. Os resultados são gravados em output/.

O PDF está na raiz e o fonte do relatório em latex/relatorio.tex. Para
recompilar, executar dentro de latex/ o comando abaixo.

~~~powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error relatorio.tex
~~~

## Questões

<details>
<summary><b>Questão 1 · One-hot encoding</b></summary>

<br>

A coluna `Produto` (Eletrônicos, Roupas, Eletrodomésticos, Livros) vira uma coluna binária por categoria, com `pandas.get_dummies`.

</details>

<details>
<summary><b>Questão 2 · Seleção de features</b></summary>

<br>

`SelectKBest` com `f_regression` escolhe as duas variáveis mais associadas ao preço do imóvel. Tamanho e quartos entram. As dummies de localização ficam de fora. O maior F é o de Tamanho (54,56).

</details>

<details>
<summary><b>Questão 3 · Min-Max e Z-score</b></summary>

<br>

Notas de Matemática e Português, em escalas diferentes, passam por `MinMaxScaler` e `StandardScaler`.

| Variável   | Mínimo | Máximo | Média | Desvio |
| ----------- | ------: | ------: | -----: | -----: |
| Matemática |      78 |      96 |   87,8 |   6,14 |
| Português  |       5 |       9 |    7,0 |   1,41 |

No Min-Max as duas ficam em \[0, 1\]. No Z-score, média 0 e desvio 1.

</details>

<details>
<summary><b>Questão 4 · Features polinomiais</b></summary>

<br>

`PolynomialFeatures` de grau 2 gera quadrados e produtos entre notas e satisfação. Na primeira linha, 8 × 4 = 32 e 7 × 4 = 28.

</details>

<details>
<summary><b>Questão 5 · Transformação linear</b></summary>

<br>

A regressão linear simples estima o número de compras a partir da idade. A correlação de Pearson entre as duas colunas originais é **0,729**.

</details>

<details>
<summary><b>Questão 6 · Transações bancárias</b></summary>

<br>

Base [`transacoes_bancarias.csv`](data/transacoes_bancarias.csv): data, produto, valor, cliente, idade, sexo e estado. Mil compras.

- **Sexo e produto.** Qui-quadrado 12,13, 19 graus de liberdade, p = 0,880, V de Cramér **0,110**. A associação é fraca.
- **Dia da semana.** Sábado concentra 163 compras (16,3%). Segunda-feira tem o menor volume, 110.
- **Valor por estado.** Min-Max dentro de cada UF. Nos 27 estados o valor normalizado vai de 0 a 1.

</details>
