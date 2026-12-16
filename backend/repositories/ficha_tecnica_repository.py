from sqlite3 import Row

from backend.database.connection import banco


def atributos(produto_id: int) -> list[Row]:
    return (
        banco()
        .execute("SELECT * FROM atributo_manual WHERE produto_id=? ORDER BY id", (produto_id,))
        .fetchall()
    )


def aplicacoes(produto_id: int) -> list[Row]:
    return (
        banco()
        .execute("SELECT * FROM aplicacao_manual WHERE produto_id=? ORDER BY id", (produto_id,))
        .fetchall()
    )


def midias(produto_id: int) -> list[Row]:
    return (
        banco()
        .execute(
            "SELECT * FROM midia_manual WHERE produto_id=? ORDER BY tipo DESC, id", (produto_id,)
        )
        .fetchall()
    )


def midia(midia_id: int) -> Row | None:
    return banco().execute("SELECT * FROM midia_manual WHERE id=?", (midia_id,)).fetchone()


def substituir_atributos(produto_id: int, linhas: list[dict]) -> None:
    banco().execute("DELETE FROM atributo_manual WHERE produto_id=?", (produto_id,))
    banco().executemany(
        """INSERT INTO atributo_manual (produto_id, campo, valor, valor_numerico, unidade)
           VALUES (:produto_id, :campo, :valor, :valor_numerico, :unidade)""",
        [{**linha, "produto_id": produto_id} for linha in linhas],
    )


def substituir_aplicacoes(produto_id: int, linhas: list[dict]) -> None:
    banco().execute("DELETE FROM aplicacao_manual WHERE produto_id=?", (produto_id,))
    banco().executemany(
        """INSERT INTO aplicacao_manual (produto_id, montadora, modelo, texto)
           VALUES (:produto_id, :montadora, :modelo, :texto)""",
        [{**linha, "produto_id": produto_id} for linha in linhas],
    )


def remover_midias(produto_id: int, ids: list[int]) -> list[str]:
    """Remove as mídias do produto e devolve os caminhos dos arquivos."""
    caminhos = []
    for ident in ids:
        # RETURNING exigiria SQLite 3.35; o projeto aceita 3.31.
        linha = (
            banco()
            .execute(
                "SELECT caminho_relativo FROM midia_manual WHERE id=? AND produto_id=?",
                (ident, produto_id),
            )
            .fetchone()
        )
        if linha is not None:
            banco().execute("DELETE FROM midia_manual WHERE id=?", (ident,))
            caminhos.append(linha[0])
    return caminhos


def definir_principal(produto_id: int, midia_id: int | None) -> bool:
    banco().execute("UPDATE midia_manual SET principal=0 WHERE produto_id=?", (produto_id,))
    if midia_id is None:
        return True
    cursor = banco().execute(
        "UPDATE midia_manual SET principal=1 WHERE id=? AND produto_id=? AND tipo='foto'",
        (midia_id, produto_id),
    )
    return cursor.rowcount == 1


def inserir_midia(produto_id: int, tipo: str, caminho: str) -> int:
    cursor = banco().execute(
        "INSERT INTO midia_manual (produto_id, tipo, caminho_relativo) VALUES (?,?,?)",
        (produto_id, tipo, caminho),
    )
    return cursor.lastrowid


_ORIGEM = """
    SELECT {colunas}, f.nome AS fornecedor, d.caminho_relativo AS documento, v.pagina, v.posicao
    FROM origem_vinculada v
    JOIN {tabela} t ON t.ocorrencia_id = v.ocorrencia_id
    JOIN fornecedor f ON f.id = v.fornecedor_id
    JOIN documento d ON d.id = v.documento_id
    WHERE v.produto_id = ? AND t.revisado = 1
    ORDER BY f.nome, d.caminho_relativo, v.pagina, v.posicao, t.id
"""


def evidencias(produto_id: int) -> dict[str, list[Row]]:
    """Campos conferidos das ocorrências vinculadas, cada um com sua origem."""
    consultas = {
        "atributos": ("atributo_fonte", "t.campo, t.valor_lido, t.unidade"),
        "aplicacoes": ("aplicacao_fonte", "t.texto, t.montadora, t.modelo"),
        "codigos": ("codigo_fonte", "t.tipo, t.marca, t.codigo"),
    }
    return {
        chave: banco()
        .execute(_ORIGEM.format(tabela=tabela, colunas=colunas), (produto_id,))
        .fetchall()
        for chave, (tabela, colunas) in consultas.items()
    }


def pendencias(produto_id: int) -> int:
    """Conta os campos ainda não conferidos das ocorrências vinculadas à ficha."""
    partes = " UNION ALL ".join(
        f"SELECT ocorrencia_id FROM {tabela} WHERE revisado = 0"
        for tabela in ("codigo_fonte", "atributo_fonte", "aplicacao_fonte", "midia_fonte")
    )
    consulta = f"""
        SELECT count(*) FROM ({partes}) p
        JOIN origem_vinculada v ON v.ocorrencia_id = p.ocorrencia_id
        WHERE v.produto_id = ?
    """
    return banco().execute(consulta, (produto_id,)).fetchone()[0]
