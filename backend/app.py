import os
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, redirect, request, url_for

from backend.controllers.fornecedor_controller import empresas
from backend.controllers.produto_controller import paginas
from backend.database.connection import RAIZ, fechar, inicializar
from backend.database.migracoes import migrar


def verificar_origem() -> None:
    origem = request.headers.get("Origin")
    if request.method == "POST" and (
        request.headers.get("Sec-Fetch-Site") == "cross-site"
        or (origem and urlsplit(origem).netloc != request.host)
    ):
        abort(403)


UM_ANO = 365 * 24 * 60 * 60


class Aplicacao(Flask):
    def get_send_file_max_age(self, filename: str | None) -> int | None:
        # Só os estáticos com versão na URL ficam em cache: a versão muda com o arquivo.
        if request.endpoint == "static" and request.args.get("v"):
            return UM_ANO
        return super().get_send_file_max_age(filename)


def versionar_estaticos(app: Flask) -> None:
    pasta = Path(app.static_folder)

    @app.url_defaults
    def versao(endpoint: str, valores: dict) -> None:
        if endpoint == "static" and "v" not in valores:
            arquivo = pasta / valores.get("filename", "")
            if arquivo.is_file():
                valores["v"] = int(arquivo.stat().st_mtime)


def create_app(caminho: Path | None = None) -> Flask:
    app = Aplicacao(
        __name__,
        template_folder=str(RAIZ / "frontend/templates"),
        static_folder=str(RAIZ / "frontend/static"),
    )
    app.config["BANCO"] = caminho or Path(
        os.environ.get("ETB_BANCO", RAIZ / "instance/catalogo-etb.db")
    )
    # As imagens manuais ficam fora da pasta pública, ao lado do banco.
    app.config["MIDIAS"] = Path(app.config["BANCO"]).parent / "produtos"
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024 * 1024
    inicializar(app.config["BANCO"])
    migrar(app.config["BANCO"])
    app.teardown_appcontext(fechar)
    app.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
    app.before_request(verificar_origem)
    versionar_estaticos(app)
    app.register_blueprint(empresas)
    app.register_blueprint(paginas)
    app.add_url_rule("/", "inicio", lambda: redirect(url_for("paginas.catalogo")))
    return app
