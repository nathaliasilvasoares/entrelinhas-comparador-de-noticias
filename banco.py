import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime

ARQUIVO = os.environ.get("HISTORICO_DB", "historico.db")


def _conectar():
    con = sqlite3.connect(ARQUIVO)
    con.row_factory = sqlite3.Row
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS comparacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            criado_em TEXT NOT NULL,
            portais TEXT NOT NULL,
            noticias TEXT NOT NULL,
            resultado TEXT NOT NULL
        )
        """
    )
    return con


def salvar(escolhidas, resultado):
    noticias = [
        {"portal": nome, "titulo": n["title"], "link": n.get("link", "")}
        for nome, n in escolhidas.items()
    ]
    with closing(_conectar()) as con, con:
        con.execute(
            "INSERT INTO comparacoes (criado_em, portais, noticias, resultado) VALUES (?, ?, ?, ?)",
            (
                datetime.now().strftime("%d/%m/%Y %H:%M"),
                ", ".join(escolhidas.keys()),
                json.dumps(noticias, ensure_ascii=False),
                resultado,
            ),
        )


def listar():
    with closing(_conectar()) as con:
        linhas = con.execute("SELECT * FROM comparacoes ORDER BY id DESC").fetchall()
    itens = []
    for linha in linhas:
        item = dict(linha)
        item["noticias"] = json.loads(item["noticias"])
        itens.append(item)
    return itens


def apagar(id_comparacao):
    with closing(_conectar()) as con, con:
        con.execute("DELETE FROM comparacoes WHERE id = ?", (id_comparacao,))