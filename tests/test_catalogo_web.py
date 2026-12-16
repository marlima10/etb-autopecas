import sqlite3
import tempfile
import unittest
from pathlib import Path


class CatalogoWeb(unittest.TestCase):
    def setUp(self):
        from backend.app import create_app

        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.banco = Path(pasta.name) / "catalogo.db"
        self.abrir = lambda: create_app(self.banco).test_client()
        self.web = self.abrir()

    def fornecedor(self, nome):
        resposta = self.web.post("/fornecedores", data={"nome": nome})
        self.assertEqual(resposta.status_code, 303)

    def produto(self, codigo, nome="Modelo", refs=(), caminho="/produtos/novo"):
        return self.web.post(
            caminho,
            data={
                "codigo_etb": codigo,
                "nome": nome,
                "categoria": "Peças",
                "fornecedor_id": [str(f) for f, c, v in refs],
                "codigo_original": [c for f, c, v in refs],
                "variante": [v for f, c, v in refs],
            },
        )

    def buscar(self, **filtros):
        resposta = self.web.get("/catalogo", query_string=filtros)
        self.assertEqual(resposta.status_code, 200)
        return resposta.get_data(as_text=True)

    def test_persistencia_apos_reabrir(self):
        self.assertEqual(self.web.get("/catalogo").status_code, 200)
        self.assertEqual(self.produto("ETB-0001").status_code, 303)
        self.web = self.abrir()
        self.assertIn("ETB-0001", self.buscar())

    def test_edicao_ficha_e_fornecedor(self):
        self.fornecedor("Fornecedor A")
        self.produto("001", refs=[(1, "0002", "")])
        self.web.post("/fornecedores/1/editar", data={"nome": "Fornecedor corrigido"})
        resposta = self.produto("001", "Peça editada", [(1, "0002", "")], "/produtos/1/editar")
        self.assertEqual(resposta.status_code, 303)
        ficha = self.web.get(resposta.location).get_data(as_text=True)
        for valor in ("Peça editada", "Fornecedor corrigido", "0002"):
            self.assertIn(valor, ficha)

    def test_conflito_desfaz_ficha_e_referencia_livre(self):
        self.fornecedor("A")
        self.produto("P1", refs=[(1, "001", "")])
        resp = self.produto("P2", refs=[(1, "002", ""), (1, "001", "")])
        self.assertEqual(resp.status_code, 409)
        self.assertIn("001", resp.get_data(as_text=True))
        self.assertEqual(self.produto("P1").status_code, 409)
        with sqlite3.connect(self.banco) as banco:
            self.assertEqual(
                banco.execute("SELECT codigo_etb FROM produto_etb").fetchall(), [("P1",)]
            )
            self.assertEqual(
                banco.execute("SELECT codigo_original FROM referencia").fetchall(), [("001",)]
            )

    def test_busca_ambigua_e_filtros_na_mesma_referencia(self):
        self.fornecedor("A")
        self.fornecedor("B")
        self.produto("P-01", refs=[(1, "00127", ""), (2, "B-904", "")])
        self.produto("P-02", refs=[(2, "00127", "")])
        for codigo in ("P-01", "P-02"):
            self.assertIn(codigo, self.buscar(q="00127"))
        filtrada = self.buscar(q="00127", fornecedor="2", categoria="Peças")
        self.assertIn("P-02", filtrada)
        self.assertNotIn("P-01", filtrada)
        self.assertIn("P-01", self.buscar(q="B-904"))
        self.assertIn("P-01", self.buscar(q="odel", categoria="Peças"))
        self.assertNotIn("P-01", self.buscar(q="127"))
        self.assertIn("Limpar filtros", self.buscar(q="inexistente"))

    def test_remover_e_reativar_referencia_preserva_identidade(self):
        self.fornecedor("A")
        self.produto("P1", refs=[(1, "0012", "Longa")])
        self.produto("P1", caminho="/produtos/1/editar")
        self.assertNotIn("P1", self.buscar(q="0012"))
        self.assertNotIn("0012", self.web.get("/produtos/1").get_data(as_text=True))
        self.produto("P1", refs=[(1, "0012", "Longa")], caminho="/produtos/1/editar")
        with sqlite3.connect(self.banco) as banco:
            self.assertEqual(banco.execute("SELECT id, ativo FROM referencia").fetchall(), [(1, 1)])

    def test_consulta_exibe_codigos_ativos_no_cartao(self):
        self.fornecedor("A")
        self.produto("P1", refs=[(1, "0012", "Longa")])
        self.assertIn("0012", self.buscar())
