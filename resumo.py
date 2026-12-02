from pathlib import Path
import openpyxl

arquivo = Path("controle.xlsx")

if not arquivo.exists():
    print("Planilha controle.xlsx ainda nao existe. Rode o registrador.py primeiro.")
    raise SystemExit(1)

wb = openpyxl.load_workbook(arquivo)
ws = wb.active

total = 0.0
quantidade = 0

for linha in ws.iter_rows(min_row=2, values_only=True):
    _, descricao, valor = linha
    if valor is not None:
        total += float(valor)
        quantidade += 1
        print(f"- {descricao}: {float(valor):.2f}")

print("-" * 30)
print(f"Total de lancamentos: {quantidade}")
print(f"Soma total: {total:.2f}")
