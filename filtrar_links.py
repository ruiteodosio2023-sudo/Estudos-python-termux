from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
entrada = base / "links_limpos.xlsx"

if not entrada.exists():
    print("Arquivo links_limpos.xlsx nao encontrado. Rode limpar_links.py primeiro.")
    raise SystemExit(1)

palavra = input("Palavra-chave para filtrar links: ").strip()
if not palavra:
    print("Digite uma palavra-chave valida.")
    raise SystemExit(1)

df = pd.read_excel(entrada)

mask_texto = df["Texto"].astype(str).str.contains(palavra, case=False, na=False)
mask_url = df["URL Destino"].astype(str).str.contains(palavra, case=False, na=False)
filtrado = df[mask_texto | mask_url].copy()

saida = base / "links_filtrados.xlsx"
filtrado.to_excel(saida, index=False)

print(f"Total na base limpa: {len(df)}")
print(f"Links encontrados com '{palavra}': {len(filtrado)}")
print(f"Salvo em: {saida}")
