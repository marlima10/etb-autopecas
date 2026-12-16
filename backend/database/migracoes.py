"""Aplica uma única vez os scripts de db/ posteriores ao esquema inicial."""

import sqlite3
from pathlib import Path

PASTA = Path(__file__).resolve().parents[2] / "db"

# Cada script, na ordem, com a tabela que ele cria. A tabela identifica bases em que o
# script foi aplicado manualmente antes do registro de migrações.
MIGRACOES: tuple[tuple[str, str], ...] = (
    ("002-autopecas.sql", "codigo_fonte"),
    ("003-ficha-manual.sql", "atributo_manual"),
)


class BaseIncompativel(RuntimeError):
    """A base não contém o esquema inicial do catálogo."""


def _tabela_existe(conexao: sqlite3.Connection, nome: str) -> bool:
    consulta = "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?"
    return conexao.execute(consulta, (nome,)).fetchone() is not None


def _aplicadas(conexao: sqlite3.Connection) -> set[str]:
    return {nome for (nome,) in conexao.execute("SELECT nome FROM etb_migracao")}


def _script_com_registro(nome: str) -> str:
    """Inclui o registro da versão na mesma transação do script."""
    texto = (PASTA / nome).read_text("utf-8")
    corpo, separador, resto = texto.rpartition("COMMIT;")
    if not separador or resto.strip():
        raise ValueError(f"A migração {nome} deve terminar com COMMIT;")
    nome_sql = nome.replace("'", "''")
    return f"{corpo}INSERT INTO etb_migracao(nome) VALUES ('{nome_sql}');\nCOMMIT;\n"


def _aplicar(conexao: sqlite3.Connection, nome: str) -> None:
    try:
        conexao.executescript(_script_com_registro(nome))
    except sqlite3.Error:
        if conexao.in_transaction:
            conexao.execute("ROLLBACK")
        # Outro processo pode ter aplicado a mesma versão ao mesmo tempo.
        if nome not in _aplicadas(conexao):
            raise


def migrar(caminho: Path) -> list[str]:
    """Aplica as migrações pendentes e devolve os nomes aplicados nesta abertura."""
    conexao = sqlite3.connect(caminho, timeout=30)
    try:
        conexao.execute("PRAGMA foreign_keys = ON")
        if not _tabela_existe(conexao, "produto_etb"):
            raise BaseIncompativel(f"{caminho} não contém o esquema inicial do catálogo.")
        conexao.execute(
            "CREATE TABLE IF NOT EXISTS etb_migracao ("
            " nome TEXT PRIMARY KEY,"
            " aplicada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        conexao.commit()
        aplicadas_agora = []
        for nome, tabela in MIGRACOES:
            if nome in _aplicadas(conexao):
                continue
            if _tabela_existe(conexao, tabela):
                conexao.execute("INSERT OR IGNORE INTO etb_migracao(nome) VALUES (?)", (nome,))
                conexao.commit()
                continue
            _aplicar(conexao, nome)
            aplicadas_agora.append(nome)
        return aplicadas_agora
    finally:
        conexao.close()
