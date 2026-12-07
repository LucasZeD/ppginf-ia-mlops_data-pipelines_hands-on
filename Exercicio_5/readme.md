# Exercício 5 — Feature Engineering e Feature Store

Na pasta do exercício, criar o ambiente e executar as seis questões no PowerShell.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
foreach ($questao in 1..6) {
    .\.venv\Scripts\python.exe "scripts/q$questao.py"
    if ($LASTEXITCODE -ne 0) { throw "Falha na questão $questao" }
}
~~~

Cada script pode ser executado separadamente. A questão 6 lê
data/transacoes_bancarias.csv. Os resultados são gravados em output/.

O PDF está na raiz e o fonte do relatório em latex/relatorio.tex. Para
recompilar, executar dentro de latex/ o comando abaixo.

~~~powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error relatorio.tex
~~~
