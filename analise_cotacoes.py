import pandas as pd

ARQUIVO_ENTRADA = "cotacoes.xlsx"
ARQUIVO_SAIDA = "relatorio_filtrado.xlsx"


def carregar_dados(caminho_arquivo):
    try:
        df = pd.read_excel(caminho_arquivo)
        if "Par" in df.columns:
            df["Par"] = df["Par"].astype(str).str.strip()
        return df
    except FileNotFoundError:
        print(f"Erro: o ficheiro '{caminho_arquivo}' nao foi encontrado.")
        return None
    except PermissionError:
        print(f"Erro: fecha '{caminho_arquivo}' no Excel antes de rodar o script.")
        return None

def filtrar_por_par(df, par_desejado):
    filtro = df[df["Par"].str.upper() == par_desejado.strip().upper()]
    return filtro


def mostrar_resumo(df, par_desejado=None):
    if par_desejado:
        df = filtrar_por_par(df, par_desejado)
        if df.empty:
            print(f"Nenhum registo encontrado para '{par_desejado}'.")
            return None

    print("=== RESUMO GERAL ===")
    print(f"Total de registos: {len(df)}")
    print(f"Pares: {', '.join(df['Par'].unique())}\n")

    print("=== ULTIMA COTACAO POR PAR ===")
    ultimas = df.sort_values("Consultado_Em").groupby("Par").tail(1)
    print(ultimas[["Par", "Compra", "Venda", "Variacao_%", "Consultado_Em"]].to_string(index=False))

    print("\n=== MEDIA DE COMPRA POR PAR ===")
    medias = df.groupby("Par")["Compra"].mean().round(4)
    print(medias.to_string())

    return df


def exportar_excel(df, caminho_saida):
    try:
        df.to_excel(caminho_saida, index=False)
        print(f"\nRelatorio guardado em '{caminho_saida}'.")
    except PermissionError:
        print(f"\nErro: fecha '{caminho_saida}' no Excel antes de exportar.")


dados = carregar_dados(ARQUIVO_ENTRADA)

if dados is not None:
    par_escolhido = input("Qual par queres analisar (ex: USD/BRL, BTC/BRL ou ENTER para todos)? ").strip()
    par_parametro = par_escolhido if par_escolhido else None

    dados_filtrados = mostrar_resumo(dados, par_parametro)

    if dados_filtrados is not None and not dados_filtrados.empty:
        exportar_excel(dados_filtrados, ARQUIVO_SAIDA)