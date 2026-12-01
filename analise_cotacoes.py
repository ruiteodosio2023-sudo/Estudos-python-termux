import pandas as pd

ARQUIVO = "cotacoes.xlsx"

df = pd.read_excel(ARQUIVO)

print("=== RESUMO GERAL ===")
print(f"Total de registos: {len(df)}")
print(f"Pares monitorizados: {', '.join(df['Par'].unique())}\n")

print("=== ÚLTIMA COTACAO POR PAR ===")
ultimas = df.sort_values("Consultado_Em").groupby("Par").tail(1)
print(ultimas[["Par", "Compra", "Venda", "Variacao_%", "Consultado_Em"]].to_string(index=False))

print("\n=== MÉDIA DE COMPRA POR PAR ===")
medias = df.groupby("Par")["Compra"].mean().round(4)
print(medias.to_string())