from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
entrada = base / "links_coletados.xlsx"
saida = base / "links_limpos.xlsx"

if not entrada.exists():
    print("Arquivo links_coletados.xlsx nao encontrado.")
    raise SystemExit(1)

df = pd.read_excel(entrada)
total_inicial = len(df)

df_limpo = df[df["Texto"].notna() & (df["Texto"].astype(str).str.strip() != "(sem texto)")].copy()
df_limpo = df_limpo.drop_duplicates(subset=["URL Destino"], keep="first")

df_limpo.to_excel(saida, index=False)

print(f"Registros iniciais: {total_inicial}")
print(f"Registros limpos e unicos: {len(df_limpo)}")
print(f"Salvo em: {saida}")
