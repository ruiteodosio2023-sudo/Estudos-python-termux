import argparse
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONFIG_PATH = BASE / "config_moedas.json"

CONFIG_PADRAO = {
    "pares": ["USD-BRL", "EUR-BRL", "BTC-BRL"],
    "alerta_btc": 300000.0,
}


def carregar_config() -> dict:
    if not CONFIG_PATH.exists():
        guardar_config(CONFIG_PADRAO)
        return CONFIG_PADRAO.copy()
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def guardar_config(dados: dict) -> None:
    with CONFIG_PATH.open("w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)


parser = argparse.ArgumentParser(description="Gere configuracoes JSON para o monitor de moedas.")
parser.add_argument("--mostrar", action="store_true", help="Mostra a configuracao atual")
parser.add_argument("--pares", help="Atualiza pares separados por virgula (ex: USD-BRL,BTC-BRL)")
parser.add_argument("--alerta-btc", type=float, help="Atualiza o valor de alerta do BTC")
args = parser.parse_args()

config = carregar_config()

if args.pares:
    config["pares"] = [p.strip().upper() for p in args.pares.split(",") if p.strip()]
if args.alerta_btc is not None:
    config["alerta_btc"] = args.alerta_btc

if args.pares or args.alerta_btc is not None:
    guardar_config(config)
    print("Configuracao atualizada com sucesso.")

if args.mostrar or (not args.pares and args.alerta_btc is None):
    print(json.dumps(config, indent=2, ensure_ascii=False))
    print(f"\nFicheiro: {CONFIG_PATH}")

