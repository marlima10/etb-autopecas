from pathlib import Path
from sqlite3 import IntegrityError

from flask import current_app

from backend.database.connection import banco
from backend.repositories import fornecedor_repository, produto_repository
from backend.services import ficha_tecnica_service
from backend.services.ficha_tecnica_service import FichaTecnica


class Conflito(ValueError):
    pass


def salvar(
    produto_id: int | None,
    dados: dict[str, str],
    referencias: list[dict[str, str]],
    ficha: FichaTecnica | None = None,
) -> int:
    """Grava ficha, referências e ficha técnica em uma transação.

    Os arquivos novos são apagados se a transação for desfeita. Os arquivos das mídias
    removidas só são apagados depois da confirmação.
    """
    pasta = Path(current_app.config["MIDIAS"])
    criados: list[Path] = []
    removidos: list[str] = []
    conexao = banco()
    try:
        with conexao:
            conexao.execute("BEGIN IMMEDIATE")
            produto_id = _gravar_produto(produto_id, dados, referencias)
            if ficha is not None:
                removidos = ficha_tecnica_service.gravar(produto_id, ficha, pasta, criados)
    except BaseException:
        for arquivo in criados:
            arquivo.unlink(missing_ok=True)
        raise
    for relativo in removidos:
        (pasta / relativo).unlink(missing_ok=True)
    return produto_id


def _gravar_produto(
    produto_id: int | None, dados: dict[str, str], referencias: list[dict[str, str]]
) -> int:
    try:
        produto_id = produto_repository.gravar_ficha(produto_id, dados)
    except IntegrityError as erro:
        raise Conflito(f"O código ETB {dados['codigo_etb']} já está cadastrado.") from erro

    produto_repository.inativar_referencias(produto_id)
    for ref in referencias:
        fornecedor = fornecedor_repository.obter(ref["fornecedor_id"])
        if fornecedor is None:
            raise ValueError("Selecione um fornecedor cadastrado.")
        if not produto_repository.vincular(produto_id, ref):
            variante = f" (variante {ref['variante']})" if ref["variante"] else ""
            raise Conflito(
                f"A referência {ref['codigo_original']}{variante} de {fornecedor['nome']} "
                "já está vinculada. Confira o código e a variante."
            )
    return produto_id
