import os
import sqlite3
from pathlib import Path
from tempfile import NamedTemporaryFile

from flask import current_app, g

RAIZ = Path(__file__).resolve().parents[2]


def inicializar(caminho: Path) -> None:
    if caminho.exists():
        return
    caminho.parent.mkdir(parents=True, exist_ok=True)
    # Publica a base somente após concluir o esquema, inclusive em aberturas simultâneas.
    with NamedTemporaryFile(dir=caminho.parent, delete=False) as arquivo:
        temporario = Path(arquivo.name)
    try:
        conexao = sqlite3.connect(temporario)
        try:
            conexao.executescript((RAIZ / "db/ETB-modelo.sql").read_text("utf-8"))
        finally:
            conexao.close()
        try:
            os.link(temporario, caminho)
        except FileExistsError:
            pass
    finally:
        temporario.unlink()


def banco() -> sqlite3.Connection:
    if "banco" not in g:
        conexao = sqlite3.connect(current_app.config["BANCO"])
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        g.banco = conexao
    return g.banco


def fechar(_erro: BaseException | None) -> None:
    conexao = g.pop("banco", None)
    if conexao is not None:
        conexao.close()
