from datetime import datetime
from pathlib import Path
import pandas as pd
import requests

url = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL,BTC-BRL"

try:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    dados = resp.json()
except requests.RequestException as erro:
    print(f"Erro ao consultar API: {erro}")
    raise SystemExit(1)
except ValueError:
    print("Resposta da API nao veio em formato JSON valido.")
    raise SystemExit(1)

agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
linhas = []

for chave, info in dados.items():
    linhas.append({
        "Par": info.get("codein") and f"{info.get('code')}/{info.get('codein')}" or chave,
        "Nome": info.get("name", ""),
        "Compra": float(info.get("bid", 0)),
        "Venda": float(info.get("ask", 0)),
        "Variacao_%": float(info.get("pctChange", 0)),
        "Consultado_Em": agora,
    })

df_novo = pd.DataFrame(linhas)
print(df_novo.to_string(index=False))

base = Path(__file__).resolve().parent
arquivo = base / "cotacoes.xlsx"

if arquivo.exists():
    df_antigo = pd.read_excel(arquivo)
    df_final = pd.concat([df_antigo, df_novo], ignore_index=True)
else:
    df_final = df_novo

df_final.to_excel(arquivo, index=False)
print(f"\nHistorico salvo em: {arquivo} (total de linhas: {len(df_final)})")
