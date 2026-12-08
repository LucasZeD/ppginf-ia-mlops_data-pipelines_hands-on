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
