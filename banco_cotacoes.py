import sqlite3
import pandas as pd

ARQUIVO_EXCEL = "cotacoes.xlsx"
ARQUIVO_DB = "cotacoes.db"


def criar_tabela(conexao):
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico_cotacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            par TEXT NOT NULL,
            compra REAL,
            venda REAL,
            variacao_pct REAL,
            consultado_em TEXT
        )
    """)
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_par_data
        ON historico_cotacoes (par, consultado_em)
    """)
    conexao.commit()


def importar_excel_para_db(caminho_excel, caminho_db):
    try:
        df = pd.read_excel(caminho_excel)
    except FileNotFoundError:
        print(f"Erro: o ficheiro '{caminho_excel}' nao foi encontrado.")
        return
    except PermissionError:
        print(f"Erro: fecha '{caminho_excel}' no Excel antes de importar.")
        return

    conexao = sqlite3.connect(caminho_db)
    criar_tabela(conexao)

    cursor = conexao.cursor()
    inseridos = 0

    for _, linha in df.iterrows():
        cursor.execute("""
            INSERT OR IGNORE INTO historico_cotacoes
                (par, compra, venda, variacao_pct, consultado_em)
            VALUES (?, ?, ?, ?, ?)
        """, (
            str(linha["Par"]).strip(),
            float(linha["Compra"]),
            float(linha["Venda"]),
            float(linha["Variacao_%"]),
            str(linha["Consultado_Em"]).strip()
        ))
        inseridos += cursor.rowcount

    conexao.commit()
    total = cursor.execute("SELECT COUNT(*) FROM historico_cotacoes").fetchone()[0]
    conexao.close()

    print(f"Novos registos inseridos: {inseridos}")
    print(f"Total de linhas na tabela: {total}")


importar_excel_para_db(ARQUIVO_EXCEL, ARQUIVO_DB)