from datetime import datetime
from pathlib import Path
import openpyxl

arquivo = Path("controle.xlsx")

if arquivo.exists():
    wb = openpyxl.load_workbook(arquivo)
    ws = wb.active
else:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Lancamentos"
    ws.append(["Data/Hora", "Descricao", "Valor"])

descricao = input("Descricao do lancamento: ").strip()
valor_texto = input("Valor (ex: 45.50): ").strip().replace(",", ".")

try:
    valor = float(valor_texto)
except ValueError:
    print("Erro: digite um valor numerico valido.")
    raise SystemExit(1)

data_hora = datetime.now().strftime("%Y-%m-%d %H:%M")
ws.append([data_hora, descricao, valor])
wb.save(arquivo)

print(f"Salvo em {arquivo}: {descricao} -> {valor:.2f}")
