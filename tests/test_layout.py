"""Layout base: estáticos versionados em cache e fontes pré-carregadas."""

import re
import tempfile
import unittest
from pathlib import Path

from backend.app import create_app


class LayoutBase(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.web = create_app(Path(pasta.name) / "catalogo.db").test_client()

    def test_estaticos_versionados_em_cache(self):
        html = self.web.get("/catalogo").text
        urls = re.findall(r'(?:href|src)="(/static/[^"]+)"', html)
        self.assertTrue(urls)
        for url in urls:
            self.assertRegex(url, r"\?v=\d+$", url)
            resposta = self.web.get(url)
            self.assertEqual(resposta.status_code, 200, url)
            self.assertIn("max-age=31536000", resposta.headers["Cache-Control"], url)
            resposta.close()

    def test_fontes_pre_carregadas(self):
        html = self.web.get("/fornecedores").text
        for fonte in ("fonts/inter.woff2", "vendor/icons/fonts/bootstrap-icons.woff2"):
            self.assertRegex(
                html, rf'<link rel="preload" href="/static/{re.escape(fonte)}\?v=\d+" as="font"'
                rf' type="font/woff2" crossorigin>'
            )

    def test_mesmo_menu_em_todas_as_paginas(self):
        menus = set()
        for rota in ("/catalogo", "/produtos/novo", "/fornecedores"):
            html = self.web.get(rota).text
            menu = re.search(r"<aside class=\"sidebar\">.*?</aside>", html, re.DOTALL).group(0)
            menus.add(re.sub(r' aria-current="page"', "", menu))
            self.assertEqual(html.count('aria-current="page"'), 1, rota)
        self.assertEqual(len(menus), 1)
