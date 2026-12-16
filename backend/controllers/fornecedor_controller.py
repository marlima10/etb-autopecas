from flask import Blueprint, abort, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue

from backend.repositories import fornecedor_repository as repo

empresas = Blueprint("empresas", __name__)


@empresas.route("/fornecedores", methods=["GET", "POST"])
@empresas.route("/fornecedores/<int:fornecedor_id>/editar", methods=["GET", "POST"])
def fornecedores(fornecedor_id: int | None = None) -> ResponseReturnValue:
    atual = repo.obter(fornecedor_id) if fornecedor_id is not None else None
    if fornecedor_id is not None and atual is None:
        abort(404)
    nome = atual["nome"] if atual else ""
    erro = ""
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        if nome:
            repo.salvar(nome, fornecedor_id)
            return redirect(url_for(".fornecedores"), code=303)
        erro = "Informe o nome do fornecedor."
    return render_template(
        "fornecedor/cadastro.html", fornecedores=repo.listar(), atual=atual, nome=nome, erro=erro
    ), 422 if erro else 200
