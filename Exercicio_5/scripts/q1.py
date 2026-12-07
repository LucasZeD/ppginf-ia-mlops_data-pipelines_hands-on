import pandas as pd
from pathlib import Path

data = {
    'Produto': [
        'Eletrônicos',
        'Roupas',
        'Eletrodomésticos',
        'Eletrônicos',
        'Livros',
        'Roupas',
        'Livros'
    ]
}

df = pd.DataFrame(data)
print("Raw df:")
print(df)

# identifica valores distintos de uma var categórica e cria uma coluna para cada categoria.
print("\nOne-hot encoded df:")
df_encoded = pd.get_dummies(df, columns=['Produto'], dtype=int)
print(df_encoded.rename(columns=lambda nome: nome.removeprefix("Produto_")).to_string(index=False))

output_dir = Path(__file__).resolve().parents[1] / "output"
output_dir.mkdir(exist_ok=True)
df_encoded.to_csv(output_dir / "q1.csv", index=False, sep=";", encoding="utf-8-sig")
