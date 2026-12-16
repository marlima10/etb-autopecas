from sqlite3 import Row

from backend.database.connection import banco


def categorias() -> list[str]:
    return [
        r[0]
        for r in banco().execute(
            "SELECT DISTINCT categoria FROM catalogo WHERE categoria <> '' ORDER BY categoria COLLATE NOCASE"
        )
    ]


def ficha(produto_id: int) -> Row | None:
    return banco().execute("SELECT * FROM catalogo WHERE id = ?", (produto_id,)).fetchone()


def referencias(produto_id: int) -> list[Row]:
    return (
        banco()
        .execute(
            """
        SELECT r.*, f.nome AS fornecedor FROM referencia r JOIN fornecedor f ON f.id = r.fornecedor_id
        WHERE r.produto_id = ? AND r.ativo = 1 ORDER BY f.nome, r.codigo_original, r.variante
    """,
            (produto_id,),
        )
        .fetchall()
    )


def gravar_ficha(produto_id: int | None, dados: dict[str, str]) -> int:
    if produto_id is None:
        cursor = banco().execute(
            """
            INSERT INTO produto_etb (codigo_etb, nome, categoria, descricao, unidade)
            VALUES (:codigo_etb, :nome, :categoria, :descricao, :unidade)
        """,
            dados,
        )
        return cursor.lastrowid
    banco().execute(
        """
        UPDATE produto_etb SET codigo_etb=:codigo_etb, nome=:nome, categoria=:categoria,
            descricao=:descricao, unidade=:unidade WHERE id=:id
    """,
        {**dados, "id": produto_id},
    )
    return produto_id


def inativar_referencias(produto_id: int) -> None:
    banco().execute("UPDATE referencia SET ativo=0 WHERE produto_id=?", (produto_id,))


def vincular(produto_id: int, referencia: dict[str, str]) -> bool:
    cursor = banco().execute(
        """
        INSERT INTO referencia (produto_id, fornecedor_id, codigo_original, variante)
        VALUES (:produto, :fornecedor_id, :codigo_original, :variante)
        ON CONFLICT(fornecedor_id, codigo_original, variante) DO UPDATE SET ativo=1
        WHERE referencia.produto_id=excluded.produto_id AND referencia.ativo=0
    """,
        {**referencia, "produto": produto_id},
    )
    return cursor.rowcount == 1
