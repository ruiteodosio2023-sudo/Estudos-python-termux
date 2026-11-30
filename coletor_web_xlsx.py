from datetime import datetime
from pathlib import Path
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from openpyxl import Workbook, load_workbook
import requests

bruto = input("URL da pagina: ").strip()
match = re.search(r"https?://[^\s\)\]]+", bruto)
if match:
    url = match.group(0)
else:
    url = bruto.strip("[]()\"'")
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url

if not url:
    print("URL invalida.")
    raise SystemExit(1)

headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 13; Mobile)"}

try:
    resposta = requests.get(url, headers=headers, timeout=15)
    resposta.raise_for_status()
except requests.RequestException as erro:
    print(f"Erro ao acessar a URL: {erro}")
    raise SystemExit(1)

sopa = BeautifulSoup(resposta.text, "html.parser")
registos = []
agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

for a in sopa.find_all("a", href=True):
    texto = " ".join(a.get_text().split()) or "(sem texto)"
    href_bruto = a["href"].strip()
    if not href_bruto or href_bruto.startswith(("#", "javascript:", "mailto:")):
        continue
    destino = urljoin(url, href_bruto)
    registos.append((url, texto, destino, agora))

arquivo_xlsx = Path(__file__).resolve().parent / "links_coletados.xlsx"

if arquivo_xlsx.exists():
    wb = load_workbook(arquivo_xlsx)
    ws = wb.active
else:
    wb = Workbook()
    ws = wb.active
    ws.title = "Links"
    ws.append(["Pagina Origem", "Texto", "URL Destino", "Coletado Em"])

for linha in registos:
    ws.append(list(linha))

wb.save(arquivo_xlsx)

print(f"Status HTTP: {resposta.status_code}")
print(f"Novos links salvos: {len(registos)}")
print(f"Planilha atualizada em: {arquivo_xlsx}")
