"""Testes de regressão do esquema. Cada teste usa uma base descartável."""

import sqlite3
import unittest
from pathlib import Path

SQL = Path(__file__).resolve().parents[1] / "db" / "ETB-modelo.sql"


class ModeloETB(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(SQL.read_text(encoding="utf-8"))
        self.db.execute("INSERT INTO fornecedor VALUES (1,'A'), (2,'B'), (3,'C')")
        self.db.execute(
            "INSERT INTO produto_etb(id,codigo_etb,nome) VALUES "
            "(1,'ETB-0001','Modelo X'), (2,'ETB-0002','Modelo Y')"
        )
        self.vincular(1, 1, "00127")
        self.vincular(2, 1, "B-904")
        self.db.commit()

    def vincular(self, fornecedor, produto, codigo, variante=""):
        return self.db.execute(
            "INSERT INTO referencia(fornecedor_id, produto_id, codigo_original, variante)"
            " VALUES (?,?,?,?)",
            (fornecedor, produto, codigo, variante),
        ).lastrowid

    def test_codigo_interno_unico(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO produto_etb(codigo_etb,nome) VALUES ('ETB-0001','Outro')"
            )

    def test_codigo_textual(self):
        codigo = self.db.execute(
            "SELECT codigo_original FROM referencia WHERE fornecedor_id=1"
        ).fetchone()[0]
        self.assertEqual(codigo, "00127")

    def test_uma_ficha_com_dois_fornecedores(self):
        dados = self.db.execute(
            "SELECT fornecedores_ativos FROM catalogo WHERE codigo_etb='ETB-0001'"
        ).fetchall()
        self.assertEqual(dados, [(2,)])

    def test_mesmo_codigo_em_outro_fornecedor(self):
        self.vincular(3, 2, "00127")
        produtos = self.db.execute(
            "SELECT produto_id FROM referencia WHERE codigo_original=? ORDER BY produto_id",
            ("00127",),
        ).fetchall()
        self.assertEqual(produtos, [(1,), (2,)])

    def test_variantes_distintas(self):
        self.vincular(1, 1, "X", "10 mm")
        self.vincular(1, 2, "X", "12 mm")
        with self.assertRaises(sqlite3.IntegrityError):
            self.vincular(1, 2, "X", "10 mm")

    def test_conflito_desfaz_transacao(self):
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute(
                "INSERT INTO produto_etb(id,codigo_etb,nome) VALUES (3,'ETB-0003','Z')"
            )
            self.vincular(3, 3, "LIVRE")
            self.vincular(1, 3, "00127")
        self.assertEqual(self.db.execute("SELECT count(*) FROM produto_etb").fetchone(), (2,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM referencia").fetchone(), (2,))

    def test_rejeita_fornecedor_inexistente(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.vincular(999, 1, "X")

    def test_referencia_inativa_nao_entra_na_contagem(self):
        self.db.execute("UPDATE referencia SET ativo=0 WHERE fornecedor_id=1")
        linha = self.db.execute("SELECT fornecedores_ativos FROM catalogo WHERE id=1").fetchone()
        self.assertEqual(linha, (1,))
