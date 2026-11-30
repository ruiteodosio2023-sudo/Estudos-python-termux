from pathlib import Path
import re

caminho_texto = input("Caminho do arquivo .txt extraido: ").strip().strip('"').strip("'")
caminho_txt = Path(caminho_texto)

if not caminho_txt.exists():
    print("Arquivo .txt nao encontrado.")
    raise SystemExit(1)

termo = input("Palavra ou expressao para buscar: ").strip()
if not termo:
    print("Digite um termo valido.")
    raise SystemExit(1)

conteudo = caminho_txt.read_text(encoding="utf-8")
blocos = re.split(r"--- Pagina (\d+) ---", conteudo)

total_ocorrencias = 0
paginas_encontradas = []

for i in range(1, len(blocos) - 1, 2):
    numero_pagina = blocos[i]
    texto_pagina = blocos[i + 1]
    ocorrencias = len(re.findall(re.escape(termo), texto_pagina, flags=re.IGNORECASE))
    if ocorrencias > 0:
        total_ocorrencias += ocorrencias
        paginas_encontradas.append((numero_pagina, ocorrencias))

print("-" * 35)
print(f"Termo: '{termo}'")
print(f"Total de ocorrencias: {total_ocorrencias}")
if paginas_encontradas:
    resumo_paginas = ", ".join(f"p. {p} ({q}x)" for p, q in paginas_encontradas)
    print(f"Paginas: {resumo_paginas}")
else:
    print("Nenhuma ocorrencia encontrada.")
