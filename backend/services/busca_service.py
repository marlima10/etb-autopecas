"""Leitura dos filtros e agrupamento dos motivos da busca por ficha ETB."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from backend.repositories import busca_repository
from backend.services.ficha_tecnica_service import CARACTERISTICAS, RELACOES, numero

CHAVES = ("q", "fornecedor", "categoria", "tensao", "montadora", "modelo", "campo", "medida")
# Filtros que ficam no painel recolhível da consulta.
AVANCADOS = ("fornecedor", "tensao", "montadora", "modelo", "campo", "medida")


@dataclass
class Busca:
    filtros: dict[str, str]
    parametros: dict = field(default_factory=dict)
    avisos: list[str] = field(default_factory=list)


def ler(args: Mapping[str, str]) -> Busca:
    """Valida os filtros. Um número inválido gera aviso e nenhum resultado."""
    filtros = {chave: args.get(chave, "").strip() for chave in CHAVES}
    busca = Busca(filtros)
    tensao = None
    if filtros["tensao"]:
        tensao = numero(filtros["tensao"])
        if tensao is None:
            busca.avisos.append("Informe a tensão em número, por exemplo 12 ou 24.")
    unidade, medida = None, None
    if filtros["campo"] or filtros["medida"]:
        carac = next((c for c in CARACTERISTICAS if c.campo == filtros["campo"]), None)
        medida = numero(filtros["medida"])
        if carac is None or medida is None:
            busca.avisos.append("Escolha a característica e informe o valor em número.")
        else:
            unidade = carac.unidades[0] if carac.unidades else None
    busca.parametros = {
        **{k: filtros[k] for k in ("fornecedor", "categoria", "montadora", "modelo", "campo")},
        "tensao": tensao,
        "unidade": unidade,
        "medida": medida,
    }
    return busca


def descrever(motivo: Mapping) -> str:
    """Texto de um motivo, com a origem quando ele vem de um documento."""
    if motivo["tipo"] == "etb":
        return "Código ETB correspondente"
    if motivo["tipo"] == "nome":
        return "Nome correspondente"
    if motivo["tipo"] == "referencia":
        return f"Referência {motivo['texto']} · {motivo['fornecedor']}"
    origem = (
        f"{motivo['fornecedor']}, pág. {motivo['pagina']}"
        if motivo["fornecedor"]
        else "Cadastro ETB"
    )
    if motivo["tipo"] == "codigo":
        marca = f"{motivo['marca']} " if motivo["marca"] else ""
        relacao = RELACOES.get(motivo["relacao"], motivo["relacao"])
        return f"{relacao}: {marca}{motivo['texto']} · {origem}"
    return f"Aplicação: {motivo['texto']} · {origem}"


def pesquisar(busca: Busca) -> list[dict]:
    if busca.avisos:
        return []
    fichas = busca_repository.fichas(busca.parametros)
    q = busca.filtros["q"]
    if not q:
        return [{**dict(f), "motivos": []} for f in fichas]
    por_ficha: dict[int, list[str]] = {}
    for motivo in busca_repository.motivos(q, busca.filtros["fornecedor"]):
        por_ficha.setdefault(motivo["produto_id"], []).append(descrever(motivo))
    return [{**dict(f), "motivos": por_ficha[f["id"]]} for f in fichas if f["id"] in por_ficha]
