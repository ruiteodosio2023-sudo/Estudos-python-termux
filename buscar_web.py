import re
from bs4 import BeautifulSoup
import requests

bruto = input("URL da pagina (ex: https://example.com): ").strip()
match = re.search(r"https?://[^\s\)\]]+", bruto)
if match:
    url = match.group(0)
else:
    url = bruto.strip("[]()\"'")
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url

headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 13; Mobile)"}

try:
    resposta = requests.get(url, headers=headers, timeout=15)
    resposta.raise_for_status()
except requests.RequestException as erro:
    print(f"Erro ao acessar a URL: {erro}")
    raise SystemExit(1)

sopa = BeautifulSoup(resposta.text, "html.parser")
titulo = sopa.title.string.strip() if sopa.title and sopa.title.string else "Sem titulo"

print("-" * 40)
print(f"Status HTTP: {resposta.status_code}")
print(f"Titulo: {titulo}")
print("-" * 40)

links = []
for a in sopa.find_all("a", href=True):
    texto = " ".join(a.get_text().split())
    href = a["href"].strip()
    if href and not href.startswith("#"):
        links.append((texto or "(sem texto)", href))

print(f"Total de links encontrados: {len(links)}")
for texto, href in links[:10]:
    print(f"- {texto}: {href}")

