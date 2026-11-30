from datetime import datetime
from pathlib import Path
import openpyxl

ARQUIVO = Path("controle.xlsx")


def carregar_planilha():
    if ARQUIVO.exists():
        wb = openpyxl.load_workbook(ARQUIVO)
        ws = wb.active
    else:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Lancamentos"
        ws.append(["Data/Hora", "Descricao", "Valor"])
    return wb, ws


def registrar():
    descricao = input("Descricao do lancamento: ").strip()
    valor_texto = input("Valor (ex: 45.50): ").strip().replace(",", ".")
    try:
        valor = float(valor_texto)
    except ValueError:
        print("Erro: digite um valor numerico valido.")
        return

    wb, ws = carregar_planilha()
    data_hora = datetime.now().strftime("%Y-%m-%d %H:%M")
    ws.append([data_hora, descricao, valor])
    wb.save(ARQUIVO)
    print(f"Registado: {descricao} -> {valor:.2f}")


def ver_resumo():
    if not ARQUIVO.exists():
        print("Ainda nao existem lancamentos.")
        return

    wb = openpyxl.load_workbook(ARQUIVO)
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
    print(f"Lancamentos: {quantidade} | Total: {total:.2f}")


def menu():
    while True:
        print("\n=== CONTROLE DE LANCAMENTOS ===")
        print("1 - Novo lancamento")
        print("2 - Ver resumo")
        print("0 - Sair")
        opcao = input("Escolha uma opcao: ").strip()

        if opcao == "1":
            registrar()
        elif opcao == "2":
            ver_resumo()
        elif opcao == "0":
            print("A sair...")
            break
        else:
            print("Opcao invalida.")


if __name__ == "__main__":
    menu()
