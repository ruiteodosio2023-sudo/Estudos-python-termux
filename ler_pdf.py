from pathlib import Path
from pypdf import PdfReader

caminho_texto = input("Caminho do arquivo PDF: ").strip().strip('"').strip("'")
caminho_pdf = Path(caminho_texto)

if not caminho_pdf.exists():
    pasta_download = Path("/storage/emulated/0/Download")
    candidatos = list(pasta_download.glob("*.pdf")) if pasta_download.exists() else []
    print("Arquivo PDF nao encontrado.")
    if candidatos:
        print("PDFs encontrados em Download:")
        for item in candidatos:
            print(f" - {item}")
    raise SystemExit(1)

leitor = PdfReader(caminho_pdf)
total_paginas = len(leitor.pages)
textos = []

for indice, pagina in enumerate(leitor.pages, start=1):
    conteudo = pagina.extract_text() or ""
    textos.append(f"--- Pagina {indice} ---\n{conteudo.strip()}\n")

saida = caminho_pdf.with_suffix(".txt")
saida.write_text("\n".join(textos), encoding="utf-8")

print(f"Extraidas {total_paginas} paginas para: {saida}")

