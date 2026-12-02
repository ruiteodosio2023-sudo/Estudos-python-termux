import sqlite3

ARQUIVO_DB = "cotacoes.db"


def consultar_cotacoes(caminho_db, par=None):
    conexao = sqlite3.connect(caminho_db)
    cursor = conexao.cursor()

    if par:
        cursor.execute(
            """
            SELECT id, par, compra, venda, variacao_pct, consultado_em
            FROM historico_cotacoes
            WHERE UPPER(par) = UPPER(?)
            ORDER BY id DESC
            """,
            (par.strip(),),
        )
    else:
        cursor.execute(
            """
            SELECT id, par, compra, venda, variacao_pct, consultado_em
            FROM historico_cotacoes
            ORDER BY id DESC
            LIMIT 10
            """
        )

    linhas = cursor.fetchall()
    conexao.close()
    return linhas


par_escolhido = input("Qual par queres consultar no banco (ex: USD/BRL ou ENTER para os 10 ultimos)? ").strip()
resultados = consultar_cotacoes(ARQUIVO_DB, par_escolhido if par_escolhido else None)

if not resultados:
    print("Nenhum registo encontrado no banco.")
else:
    print(f"\nTotal de registos devolvidos: {len(resultados)}")
    for registo in resultados:
        id_reg, par, compra, venda, variacao, data_hora = registo
        print(f"#{id_reg} | {par} | Compra: {compra:.4f} | Venda: {venda:.4f} | Var: {variacao:.2f}% | {data_hora}")