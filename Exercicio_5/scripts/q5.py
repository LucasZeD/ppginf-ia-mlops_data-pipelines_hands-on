from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression

data = {
    "Idade": [28, 35, 45, 22, 31],
    "Produtos_Comprados": [5, 9, 7, 3, 6],
}

df = pd.DataFrame(data)

# Ajustar uma reta para transformar a idade em uma estimativa de compras.
idade = df[["Idade"]]
modelo = LinearRegression().fit(idade, df["Produtos_Comprados"])
df["Compras_estimadas"] = modelo.predict(idade)

correlacao = df["Idade"].corr(df["Produtos_Comprados"])

print(
    f"Compras estimadas = {modelo.intercept_:.6f} "
    f"+ {modelo.coef_[0]:.6f} * Idade"
)
print(df.to_string(index=False))
print(f"\nCorrelação de Pearson (Idade, Produtos_Comprados): {correlacao:.6f}")

resumo = pd.DataFrame({
    "par": ["Idade x Produtos_Comprados"],
    "pearson": [correlacao],
})

output_dir = Path(__file__).resolve().parents[1] / "output"
output_dir.mkdir(exist_ok=True)
df.to_csv(output_dir / "q5_transformacao_linear.csv", index=False, encoding="utf-8-sig")
resumo.to_csv(output_dir / "q5_correlacao.csv", index=False, encoding="utf-8-sig")
