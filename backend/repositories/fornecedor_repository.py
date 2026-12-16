from sqlite3 import Row

from backend.database.connection import banco


def listar() -> list[Row]:
    return banco().execute("SELECT * FROM fornecedor ORDER BY nome COLLATE NOCASE, id").fetchall()


def obter(fornecedor_id: int | str) -> Row | None:
    return banco().execute("SELECT * FROM fornecedor WHERE id=?", (fornecedor_id,)).fetchone()


def salvar(nome: str, fornecedor_id: int | None) -> None:
    conexao = banco()
    with conexao:
        if fornecedor_id is None:
            conexao.execute("INSERT INTO fornecedor (nome) VALUES (?)", (nome,))
        else:
            conexao.execute("UPDATE fornecedor SET nome=? WHERE id=?", (nome, fornecedor_id))
