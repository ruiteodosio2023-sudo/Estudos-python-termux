import pandas as pd

ARQUIVO = "cotacoes.xlsx"


def carregar_dados(caminho_arquivo):
    try:
        return pd.read_excel(caminho_arquivo)
    except FileNotFoundError:
        print(f"Erro: o ficheiro '{caminho_arquivo}' nao foi encontrado.")
        return None
    except PermissionError:
        print(f"Erro: fecha '{caminho_arquivo}' no Excel antes de rodar o script.")
        return None


def mostrar_resumo(df):
    print("=== RESUMO GERAL ===")
    print(f"Total de registos: {len(df)}")
    print(f"Pares monitorizados: {', '.join(df['Par'].unique())}\n")

    print("=== ULTIMA COTACAO POR PAR ===")
    ultimas = df.sort_values("Consultado_Em").groupby("Par").tail(1)
    print(ultimas[["Par", "Compra", "Venda", "Variacao_%", "Consultado_Em"]].to_string(index=False))

    print("\n=== MEDIA DE COMPRA POR PAR ===")
    medias = df.groupby("Par")["Compra"].mean().round(4)
    print(medias.to_string())


dados = carregar_dados(ARQUIVO)

if dados is not None:
    mostrar_resumo(dados)