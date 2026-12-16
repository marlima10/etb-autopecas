"""Regras da ficha técnica manual: características, aplicações e imagens."""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from PIL import Image, UnidentifiedImageError

from backend.repositories import ficha_tecnica_repository as repo


@dataclass(frozen=True)
class Caracteristica:
    campo: str
    rotulo: str
    unidades: tuple[str, ...]  # vazio para contagens

    @property
    def contagem(self) -> bool:
        return not self.unidades


# Rótulos distintos, conforme a especificação: dentes e dentes/estrias não se confundem.
CARACTERISTICAS: tuple[Caracteristica, ...] = (
    Caracteristica("tensao", "Tensão", ("V",)),
    Caracteristica("comprimento", "Comprimento", ("mm",)),
    Caracteristica("diametro", "Diâmetro", ("mm",)),
    Caracteristica("diametro_massa", "Diâmetro da massa", ("mm",)),
    Caracteristica("diametro_coletor", "Diâmetro do coletor", ("mm",)),
    Caracteristica("laminas", "Lâminas", ()),
    Caracteristica("dentes", "Dentes", ()),
    Caracteristica("dentes_estrias", "Dentes/estrias", ()),
)
ROTULOS = {c.campo: c.rotulo for c in CARACTERISTICAS}
TIPOS_MIDIA = {"foto": "Foto", "desenho_tecnico": "Desenho técnico"}
FORMATOS = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp", "GIF": ".gif"}
_DECIMAL = re.compile(r"\d+(?:[.,]\d+)?")


@dataclass
class Imagem:
    tipo: str
    conteudo: bytes
    extensao: str
    principal: bool = False


@dataclass
class FichaTecnica:
    atributos: list[dict] = field(default_factory=list)
    aplicacoes: list[dict] = field(default_factory=list)
    imagens: list[Imagem] = field(default_factory=list)
    remover: list[int] = field(default_factory=list)
    principal: int | None = None


def numero(valor: str) -> float | None:
    return float(valor.replace(",", ".")) if _DECIMAL.fullmatch(valor) else None


def atributo(campo: str, valor: str, unidade: str) -> dict | None:
    """Normaliza uma característica. O número só é guardado quando pode ser comparado."""
    carac = next(c for c in CARACTERISTICAS if c.campo == campo)
    valor, unidade = valor.strip(), unidade.strip()
    if not valor:
        return None
    if carac.contagem:
        if not valor.isdigit():
            raise ValueError(f"{carac.rotulo}: informe um número inteiro.")
        return {"campo": campo, "valor": valor, "valor_numerico": int(valor), "unidade": None}
    if unidade and unidade not in carac.unidades:
        raise ValueError(f"{carac.rotulo}: unidade {unidade} não aceita.")
    valor_numerico = numero(valor) if unidade else None
    return {
        "campo": campo,
        "valor": valor,
        "valor_numerico": valor_numerico,
        "unidade": unidade or None,
    }


def aplicacao(montadora: str, modelo: str, texto: str) -> dict | None:
    linha = {"montadora": montadora.strip(), "modelo": modelo.strip(), "texto": texto.strip()}
    if not any(linha.values()):
        return None
    return {chave: valor or None for chave, valor in linha.items()}


def imagem(tipo: str, nome: str, conteudo: bytes) -> Imagem:
    """Aceita somente imagens que o Pillow reconhece, pelo conteúdo e não pela extensão."""
    try:
        with Image.open(BytesIO(conteudo)) as figura:
            formato = figura.format
            figura.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as erro:
        raise ValueError(f"O arquivo {nome} não é uma imagem válida.") from erro
    if formato not in FORMATOS:
        raise ValueError(f"O formato de {nome} não é aceito. Use PNG, JPEG, WEBP ou GIF.")
    return Imagem(tipo, conteudo, FORMATOS[formato])


def gravar(produto_id: int, ficha: FichaTecnica, pasta: Path, criados: list[Path]) -> list[str]:
    """Grava a ficha na transação aberta. Devolve os arquivos a apagar após a confirmação.

    Cada arquivo novo entra em ``criados`` assim que é escrito, para que quem chamou
    possa apagá-lo se a transação for desfeita.
    """
    repo.substituir_atributos(produto_id, ficha.atributos)
    repo.substituir_aplicacoes(produto_id, ficha.aplicacoes)
    removidos = repo.remover_midias(produto_id, ficha.remover)
    principal = ficha.principal if ficha.principal not in ficha.remover else None
    for item in ficha.imagens:
        relativo = f"{produto_id}/{uuid4().hex}{item.extensao}"
        destino = pasta / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(item.conteudo)
        criados.append(destino)
        ident = repo.inserir_midia(produto_id, item.tipo, relativo)
        if item.principal:
            principal = ident
    if not repo.definir_principal(produto_id, principal):
        raise ValueError("Escolha como foto principal uma foto desta peça.")
    return removidos


RELACOES = {
    "original": "Original",
    "motor_partida": "Motor de partida",
    "substitui": "Substitui",
    "cap": "CAP",
    "citada": "Citada",
}


def _comparavel(valor: str) -> str:
    return valor.strip().replace(",", ".")


def divergente(manual: Mapping | None, valor_lido: str, unidade: str | None) -> bool:
    """Indica se a fonte contradiz o cadastro ETB. Unidade pendente não conta como diferença."""
    if manual is None:
        return False
    if _comparavel(manual["valor"]) != _comparavel(valor_lido):
        return True
    return bool(manual["unidade"] and unidade and manual["unidade"] != unidade)


def atributos_das_fontes(manuais: list[Mapping], fontes: list[Mapping]) -> list[dict]:
    """Acrescenta a cada característica lida nas fontes as marcas de divergência e de unidade."""
    por_campo = {m["campo"]: m for m in manuais}
    contagens = {c.campo for c in CARACTERISTICAS if c.contagem}
    return [
        {
            **dict(f),
            "divergente": divergente(por_campo.get(f["campo"]), f["valor_lido"], f["unidade"]),
            "unidade_pendente": not f["unidade"] and f["campo"] not in contagens,
        }
        for f in fontes
    ]
