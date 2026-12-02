from pathlib import Path
from urllib.parse import urlparse
import pandas as pd

base = Path(__file__).resolve().parent
entrada = base / "links_limpos.xlsx"

if not entrada.exists():
    print("Arquivo links_limpos.xlsx nao encontrado. Rode limpar_links.py primeiro.")
    raise SystemExit(1)

df = pd.read_excel(entrada)

def extrair_dominio(url):
    try:
        return urlparse(str(url)).netloc.lower().removeprefix("www.")
    except Exception:
        return "desconhecido"

df["Dominio Destino"] = df["URL Destino"].apply(extrair_dominio)

resumo = (
    df.groupby("Dominio Destino", as_index=False)
    .agg(
        total_links=("URL Destino", "count"),
        exemplos_texto=("Texto", lambda s: " | ".join(s.dropna().astype(str).unique()[:2])),
    )
    .sort_values(by="total_links", ascending=False)
)

saida = base / "resumo_dominios.xlsx"
resumo.to_excel(saida, index=False)

print(f"Total de dominios unicos: {len(resumo)}")
print("\nTop 10 dominios por quantidade de links:")
print(resumo[["Dominio Destino", "total_links"]].head(10).to_string(index=False))
print(f"\nResumo salvo em: {saida}")
