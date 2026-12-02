import argparse
from datetime import datetime
from pathlib import Path
import pandas as pd
import requests

parser = argparse.ArgumentParser(description="Consulta cotacoes via API e regista historico.")
parser.add_argument(
    "--pares",
    default="USD-BRL,EUR-BRL,BTC-BRL",
    help="Lista de pares separados por virgula (ex: USD-BRL,EUR-BRL,BTC-BRL)",
)
parser.add_argument(
    "--alerta-btc",
    type=float,
    default=0.0,
    help="Valor de compra em BRL para disparar alerta no BTC (0 desativa)",
)
args = parser.parse_args()

pares_limpos = ",".join(p.strip().upper() for p in args.pares.split(",") if p.strip())
if not pares_limpos:
    print("Informe pelo menos um par valido.")
    raise SystemExit(1)

url = f"https://economia.awesomeapi.com.br/json/last/{pares_limpos}"

try:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    dados = resp.json()
except requests.RequestException as erro:
    print(f"Erro ao consultar API: {erro}")
    raise SystemExit(1)
except ValueError:
    print("Resposta JSON invalida.")
    raise SystemExit(1)

agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
linhas = []

for chave, info in dados.items():
    compra = float(info.get("bid", 0))
    par = f"{info.get('code')}/{info.get('codein')}" if info.get("codein") else chave
    linhas.append({
        "Par": par,
        "Nome": info.get("name", ""),
        "Compra": compra,
        "Venda": float(info.get("ask", 0)),
        "Variacao_%": float(info.get("pctChange", 0)),
        "Consultado_Em": agora,
    })
    if "BTC" in par and args.alerta_btc > 0 and compra >= args.alerta_btc:
        print(f"ALERTA: {par} em {compra:.2f} (acima de {args.alerta_btc:.2f})")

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
print(f"\nTotal de linhas na cotacoes.xlsx: {len(df_final)}")
