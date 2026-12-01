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
    conexao.commit()


def importar_excel_para_db(caminho_excel, caminho_db):
    df = pd.read_excel(caminho_excel)
    conexao = sqlite3.connect(caminho_db)
    criar_tabela(conexao)

    cursor = conexao.cursor()
    for _, linha in df.iterrows():
        cursor.execute("""
            INSERT INTO historico_cotacoes (par, compra, venda, variacao_pct, consultado_em)
            VALUES (?, ?, ?, ?, ?)
        """, (
            str(linha["Par"]).strip(),
            float(linha["Compra"]),
            float(linha["Venda"]),
            float(linha["Variacao_%"]),
            str(linha["Consultado_Em"])
        ))

    conexao.commit()
    total = cursor.execute("SELECT COUNT(*) FROM historico_cotacoes").fetchone()[0]
    conexao.close()
    print(f"Importacao concluida. Total de linhas na tabela: {total}")


importar_excel_para_db(ARQUIVO_EXCEL, ARQUIVO_DB)