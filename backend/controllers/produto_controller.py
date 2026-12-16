from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask.typing import ResponseReturnValue
from werkzeug.datastructures import MultiDict

from backend.repositories import ficha_tecnica_repository as ficha_repo
from backend.repositories import fornecedor_repository
from backend.repositories import produto_repository as repo
from backend.services import busca_service
from backend.services import ficha_tecnica_service as tecnica
from backend.services.produto_service import Conflito, salvar

paginas = Blueprint("paginas", __name__)


@paginas.get("/catalogo")
def catalogo() -> str:
    busca = busca_service.ler(request.args)
    filtros = busca.filtros
    return render_template(
        "catalogo/consulta.html",
        produtos=busca_service.pesquisar(busca),
        filtros=filtros,
        avisos=busca.avisos,
        avancados=any(filtros[k] for k in busca_service.AVANCADOS),
        caracteristicas=tecnica.CARACTERISTICAS,
        categorias=repo.categorias(),
        fornecedores=fornecedor_repository.listar(),
        modo="lista" if request.args.get("modo") == "lista" else "cartoes",
    )


@paginas.get("/produtos/<int:produto_id>")
def detalhes(produto_id: int) -> str:
    produto = repo.ficha(produto_id)
    if produto is None:
        abort(404)
    atributos = ficha_repo.atributos(produto_id)
    fontes = ficha_repo.evidencias(produto_id)
    return render_template(
        "catalogo/detalhes.html",
        produto=produto,
        refs=repo.referencias(produto_id),
        atributos=atributos,
        atributos_fonte=tecnica.atributos_das_fontes(atributos, fontes["atributos"]),
        aplicacoes_fonte=fontes["aplicacoes"],
        codigos_fonte=fontes["codigos"],
        pendencias=ficha_repo.pendencias(produto_id),
        relacoes=tecnica.RELACOES,
        aplicacoes=ficha_repo.aplicacoes(produto_id),
        midias=ficha_repo.midias(produto_id),
        rotulos=tecnica.ROTULOS,
        tipos_midia=tecnica.TIPOS_MIDIA,
    )


@paginas.get("/midias/manual/<int:midia_id>")
def midia(midia_id: int) -> ResponseReturnValue:
    linha = ficha_repo.midia(midia_id)
    if linha is None:
        abort(404)
    return send_from_directory(current_app.config["MIDIAS"], linha["caminho_relativo"])


def _linhas(form: MultiDict, colunas: tuple[str, ...], aviso: str) -> list[tuple[str, ...]]:
    valores = [form.getlist(k) for k in colunas]
    if len({len(v) for v in valores}) != 1:
        raise ValueError(aviso)
    return list(zip(*valores))


def _inteiros(valores: list[str]) -> list[int]:
    try:
        return [int(v) for v in valores if v]
    except ValueError as erro:
        raise ValueError("Seleção de imagem inválida.") from erro


def _ler_ficha(form: MultiDict, arquivos: MultiDict) -> tecnica.FichaTecnica:
    ficha = tecnica.FichaTecnica()
    for carac in tecnica.CARACTERISTICAS:
        linha = tecnica.atributo(
            carac.campo, form.get(carac.campo, ""), form.get(f"unidade_{carac.campo}", "")
        )
        if linha:
            ficha.atributos.append(linha)
    colunas = ("montadora", "modelo", "aplicacao_texto")
    for linha in _linhas(form, colunas, "Confira os campos das aplicações."):
        aplicacao = tecnica.aplicacao(*linha)
        if aplicacao:
            ficha.aplicacoes.append(aplicacao)
    for campo, tipo in (
        ("foto_principal", "foto"),
        ("fotos", "foto"),
        ("desenhos", "desenho_tecnico"),
    ):
        for arquivo in arquivos.getlist(campo):
            if arquivo and arquivo.filename:
                item = tecnica.imagem(tipo, arquivo.filename, arquivo.read())
                item.principal = campo == "foto_principal"
                ficha.imagens.append(item)
    ficha.remover = _inteiros(form.getlist("remover_midia"))
    principal = _inteiros([form.get("principal_midia", "")])
    ficha.principal = principal[0] if principal else None
    return ficha


def _form_tecnico(form: MultiDict) -> tuple[dict, list[dict]]:
    """Devolve ao formulário os valores digitados quando a gravação é recusada."""
    atributos = {
        c.campo: {"valor": form.get(c.campo, ""), "unidade": form.get(f"unidade_{c.campo}", "")}
        for c in tecnica.CARACTERISTICAS
    }
    colunas = ("montadora", "modelo", "aplicacao_texto")
    try:
        linhas = _linhas(form, colunas, "")
    except ValueError:
        linhas = []
    aplicacoes = [dict(zip(("montadora", "modelo", "texto"), linha)) for linha in linhas]
    return atributos, [a for a in aplicacoes if any(a.values())]


@paginas.route("/produtos/novo", methods=["GET", "POST"])
@paginas.route("/produtos/<int:produto_id>/editar", methods=["GET", "POST"])
def cadastro(produto_id: int | None = None) -> ResponseReturnValue:
    produto = repo.ficha(produto_id) if produto_id is not None else {}
    if produto is None:
        abort(404)
    refs = repo.referencias(produto_id) if produto_id is not None else []
    atributos = {a["campo"]: a for a in (ficha_repo.atributos(produto_id) if produto_id else [])}
    aplicacoes = ficha_repo.aplicacoes(produto_id) if produto_id else []
    erro, status = "", 200
    if request.method == "POST":
        produto = {
            k: request.form.get(k, "").strip()
            for k in ("codigo_etb", "nome", "descricao", "categoria", "unidade")
        }
        com_ficha = request.form.get("ficha_tecnica") == "1"
        if com_ficha:
            atributos, aplicacoes = _form_tecnico(request.form)
        colunas = ("fornecedor_id", "codigo_original", "variante")
        try:
            linhas = _linhas(request.form, colunas, "Confira os campos das referências.")
            refs = [dict(zip(colunas, (v.strip() for v in linha))) for linha in linhas]
            refs = [r for r in refs if any(r.values())]
            if not produto["codigo_etb"] or not produto["nome"]:
                raise ValueError("Preencha o código ETB e o nome da peça.")
            if any(not r["fornecedor_id"] or not r["codigo_original"] for r in refs):
                raise ValueError("Informe fornecedor e código para cada referência.")
            ficha = _ler_ficha(request.form, request.files) if com_ficha else None
            ident = salvar(produto_id, produto, refs, ficha)
            return redirect(url_for(".detalhes", produto_id=ident), code=303)
        except ValueError as exc:
            erro, status = str(exc), 409 if isinstance(exc, Conflito) else 422
    return render_template(
        "produto/cadastro.html",
        produto=produto,
        refs=refs,
        atributos=atributos,
        aplicacoes=aplicacoes,
        midias=ficha_repo.midias(produto_id) if produto_id else [],
        caracteristicas=tecnica.CARACTERISTICAS,
        tipos_midia=tecnica.TIPOS_MIDIA,
        erro=erro,
        editando=produto_id,
        fornecedores=fornecedor_repository.listar(),
        categorias=repo.categorias(),
    ), status
