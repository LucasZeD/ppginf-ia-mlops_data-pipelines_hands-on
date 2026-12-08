import ast
from pathlib import Path

import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler, PolynomialFeatures, StandardScaler


def codificar_produtos(output_dir):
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

    df_encoded.to_csv(output_dir / "q1.csv", index=False, sep=";", encoding="utf-8-sig")


def selecionar_atributos(output_dir):
    data = {
        'Tamanho': [150, 120, 180, 130, 160],
        'Quartos': [3, 2, 4, 3, 4],
        'Preço': [200000, 180000, 250000, 190000, 220000],
        'Localização': ['Norte', 'Leste', 'Oeste', 'Sul', 'Centro']
    }

    df = pd.DataFrame(data)

    # separating target from parameters
    x = df.drop(columns="Preço")
    y = df["Preço"]

    # encoding categorical data
    x = pd.get_dummies(x, columns=["Localização"], dtype=int)

    # selecting top 2 features by value
    selector = SelectKBest(score_func=f_regression, k=2)
    selector.fit(x, y)

    results = pd.DataFrame({
        "feature": x.columns,
        "f_value": selector.scores_,
        "p_value": selector.pvalues_,
        "selected": selector.get_support()
    })

    # sort by value
    results = results.sort_values("f_value", ascending=False)

    # export
    results.to_csv(output_dir / "q2_feature_rank.csv", index=False, encoding="utf-8-sig")

    selected_feats = x.loc[:, selector.get_support()]
    selected_feats.to_csv(output_dir / "q2_feature_selection.csv", index=False, encoding="utf-8-sig")

    print("\nFeature ranking:")
    print(results.to_string(index=False))

    print("\nSelected features:")
    print(selected_feats.columns.tolist())


def reescalar_notas(output_dir):
    data = {
        "Matemática": [85, 92, 78, 96, 88],
        "Português": [7, 5, 8, 9, 6],
    }

    df = pd.DataFrame(data)
    print("Notas originais:")
    print(df.to_string(index=False))

    # Min-Max: (x - xmin) / (xmax - xmin), intervalo [0, 1]
    scaler_mm = MinMaxScaler()
    minmax = pd.DataFrame(
        scaler_mm.fit_transform(df),
        columns=["Matemática_minmax", "Português_minmax"],
    )

    # Z-score: (x - média) / desvio, com desvio populacional (StandardScaler)
    scaler_z = StandardScaler()
    zscore = pd.DataFrame(
        scaler_z.fit_transform(df),
        columns=["Matemática_zscore", "Português_zscore"],
    )

    resultado = pd.concat([df, minmax, zscore], axis=1)

    parametros = pd.DataFrame({
        "variavel": df.columns,
        "min": scaler_mm.data_min_,
        "max": scaler_mm.data_max_,
        "media": scaler_z.mean_,
        "desvio": scaler_z.scale_,
    })

    print("\nParâmetros usados nas fórmulas:")
    print(parametros.to_string(index=False))

    print("\nNotas normalizadas (Min-Max) e padronizadas (Z-score):")
    amostra = resultado.copy()
    amostra.columns = ["Mat.", "Port.", "Mat. MM", "Port. MM", "Mat. Z", "Port. Z"]
    print(amostra.to_string(index=False, float_format="{:.3f}".format))

    resultado.to_csv(output_dir / "q3_escalas.csv", index=False, encoding="utf-8-sig")
    parametros.to_csv(output_dir / "q3_parametros.csv", index=False, encoding="utf-8-sig")


def gerar_features_polinomiais(output_dir):
    data = {
        "Nota_Matemática": [8, 7, 9, 6, 8],
        "Nota_Português": [7, 6, 8, 5, 7],
        "Satisfação_Curso": [4, 3, 5, 2, 4],
    }

    df = pd.DataFrame(data)
    print("Notas e satisfação originais:")
    print(df.to_string(index=False))

    # grau 2: quadrados e produtos entre as colunas, sem o termo constante
    poly = PolynomialFeatures(degree=2, include_bias=False)
    transformado = poly.fit_transform(df)
    nomes = poly.get_feature_names_out(df.columns)
    df_poly = pd.DataFrame(transformado, columns=nomes)

    print("\nFeatures polinomiais (grau 2):")
    amostra = df_poly.copy()
    amostra.columns = ["Mat", "Port", "Sat", "Mat^2", "Mat*Port", "Mat*Sat", "Port^2", "Port*Sat", "Sat^2"]
    print(amostra.to_string(index=False, float_format="{:.0f}".format))

    df_poly.to_csv(output_dir / "q4_polynomial.csv", index=False, encoding="utf-8-sig")


def ajustar_regressao_linear(output_dir):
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

    df.to_csv(output_dir / "q5_transformacao_linear.csv", index=False, encoding="utf-8-sig")
    resumo.to_csv(output_dir / "q5_correlacao.csv", index=False, encoding="utf-8-sig")


def analisar_transacoes(output_dir, data_path):
    DIAS = {
        0: "segunda-feira",
        1: "terça-feira",
        2: "quarta-feira",
        3: "quinta-feira",
        4: "sexta-feira",
        5: "sábado",
        6: "domingo",
    }
    ORDEM_DIAS = [
        "domingo",
        "segunda-feira",
        "terça-feira",
        "quarta-feira",
        "quinta-feira",
        "sexta-feira",
        "sábado",
    ]


    def minmax_grupo(serie):
        minimo = serie.min()
        maximo = serie.max()
        if maximo == minimo:
            return pd.Series(0.0, index=serie.index)
        return (serie - minimo) / (maximo - minimo)


    df = pd.read_csv(data_path)
    df["Data"] = pd.to_datetime(df["Data"])

    estado = df["Estado"].apply(ast.literal_eval)
    df["UF"] = estado.apply(lambda par: par[0])
    df["Estado_nome"] = estado.apply(lambda par: par[1])

    # --- Sexo e tipo de produto: one-hot + qui-quadrado e correlação ---
    produto = pd.get_dummies(df["Produto"], dtype=int)
    sexo = (df["Sexo"] == "Feminino").astype(int)

    # Comparar cada produto com os demais em uma tabela 2 x 2.
    testes = [
        chi2_contingency(pd.crosstab(produto[nome], sexo), correction=False)
        for nome in produto.columns
    ]
    correlacao = produto.apply(lambda coluna: coluna.corr(sexo))

    contagem = pd.crosstab(df["Produto"], df["Sexo"])
    associacao = pd.DataFrame({
        "produto": produto.columns,
        "n_feminino": contagem["Feminino"].reindex(produto.columns).to_numpy(),
        "n_masculino": contagem["Masculino"].reindex(produto.columns).to_numpy(),
        "correlacao": correlacao.to_numpy(),
        "chi2": [teste.statistic for teste in testes],
        "p_valor": [teste.pvalue for teste in testes],
    })
    associacao = associacao.sort_values("correlacao", key=lambda s: s.abs(), ascending=False)

    tabela = pd.crosstab(df["Sexo"], df["Produto"])
    qui2, p_global, gl, _ = chi2_contingency(tabela)
    n = int(tabela.to_numpy().sum())
    linhas, colunas = tabela.shape
    cramer = (qui2 / (n * (min(linhas, colunas) - 1))) ** 0.5

    global_df = pd.DataFrame({
        "chi2": [qui2],
        "p_valor": [p_global],
        "graus_liberdade": [gl],
        "cramer_v": [cramer],
        "n": [n],
    })

    print("Associação global Sexo x Produto:")
    print(global_df.to_string(index=False))
    print("\nAssociação por produto (Sexo Feminino = 1):")
    print(associacao.to_string(index=False))

    # --- Dia da semana com mais compras ---
    df["dia_semana"] = df["Data"].dt.day_of_week.map(DIAS)
    contagem_dias = df["dia_semana"].value_counts().reindex(ORDEM_DIAS, fill_value=0)
    dias_df = contagem_dias.rename("compras").reset_index()
    dias_df.columns = ["dia_semana", "compras"]
    dias_df["proporcao"] = dias_df["compras"] / dias_df["compras"].sum()

    dia_topo = dias_df.loc[dias_df["compras"].idxmax()]
    print("\nCompras por dia da semana:")
    print(dias_df.to_string(index=False))
    print(f"\nDia com mais compras: {dia_topo['dia_semana']} ({int(dia_topo['compras'])})")

    # --- Valor na escala 0 a 1 dentro de cada estado ---
    df["Valor_norm"] = df.groupby("UF")["Valor"].transform(minmax_grupo)

    resumo_estado = (
        df.groupby(["UF", "Estado_nome"], as_index=False)
        .agg(
            n=("Valor", "size"),
            valor_min=("Valor", "min"),
            valor_max=("Valor", "max"),
            norm_min=("Valor_norm", "min"),
            norm_max=("Valor_norm", "max"),
        )
        .sort_values("UF")
    )

    print("\nMin-Max do valor por estado:")
    print(resumo_estado.to_string(index=False))
    print(
        "\nEstados com norm_min = 0 e norm_max = 1:",
        int(((resumo_estado["norm_min"] == 0) & (resumo_estado["norm_max"] == 1)).sum()),
        "de",
        len(resumo_estado),
    )

    amostra = df[["Data", "Produto", "UF", "Estado_nome", "Valor", "Valor_norm"]].copy()
    amostra["Data"] = amostra["Data"].dt.strftime("%Y-%m-%d %H:%M:%S")

    associacao.to_csv(output_dir / "q6_sexo_produto.csv", index=False, encoding="utf-8-sig")
    global_df.to_csv(output_dir / "q6_sexo_produto_global.csv", index=False, encoding="utf-8-sig")
    dias_df.to_csv(output_dir / "q6_dia_semana.csv", index=False, encoding="utf-8-sig")
    resumo_estado.to_csv(output_dir / "q6_valor_estado.csv", index=False, encoding="utf-8-sig")
    amostra.to_csv(output_dir / "q6_valor_norm.csv", index=False, encoding="utf-8-sig")


def main():
    base = Path(__file__).resolve().parent
    output_dir = base / "output"
    output_dir.mkdir(exist_ok=True)
    data_path = base / "data" / "transacoes_bancarias.csv"

    print("\nQuestao 1")
    codificar_produtos(output_dir)

    print("\nQuestao 2")
    selecionar_atributos(output_dir)

    print("\nQuestao 3")
    reescalar_notas(output_dir)

    print("\nQuestao 4")
    gerar_features_polinomiais(output_dir)

    print("\nQuestao 5")
    ajustar_regressao_linear(output_dir)

    print("\nQuestao 6")
    analisar_transacoes(output_dir, data_path)


if __name__ == "__main__":
    main()
