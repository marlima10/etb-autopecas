import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from backend.database import migracoes
from backend.database.connection import RAIZ


class Migracoes(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)
        self.path = self.pasta / "catalogo.db"
        db = sqlite3.connect(self.path)
        db.executescript((RAIZ / "db/ETB-modelo.sql").read_text())
        db.execute("INSERT INTO fornecedor VALUES (1,'Anterior')")
        db.commit()
        db.close()

    def consultar(self, sql):
        db = sqlite3.connect(self.path)
        try:
            return db.execute(sql).fetchall()
        finally:
            db.close()

    def test_falha_desfaz_a_versao_e_preserva_dados(self):
        (self.pasta / "002-autopecas.sql").write_text(
            (RAIZ / "db/002-autopecas.sql").read_text())
        (self.pasta / "009-quebrada.sql").write_text(
            "BEGIN;\nCREATE TABLE parcial (id INTEGER);\nSELECT * FROM inexistente;\nCOMMIT;\n")
        lista = (("002-autopecas.sql", "codigo_fonte"), ("009-quebrada.sql", "parcial"))
        with (
            mock.patch.object(migracoes, "PASTA", self.pasta),
            mock.patch.object(migracoes, "MIGRACOES", lista),
            self.assertRaises(sqlite3.Error),
        ):
            migracoes.migrar(self.path)
        self.assertEqual(self.consultar("SELECT nome FROM etb_migracao"), [("002-autopecas.sql",)])
        self.assertEqual(self.consultar("SELECT name FROM sqlite_master WHERE name='parcial'"), [])
        self.assertEqual(self.consultar("SELECT nome FROM fornecedor"), [("Anterior",)])

    def test_recusa_base_sem_esquema_inicial(self):
        vazio = self.pasta / "outro.db"
        sqlite3.connect(vazio).close()
        with self.assertRaises(migracoes.BaseIncompativel):
            migracoes.migrar(vazio)
        self.path = vazio
        self.assertEqual(self.consultar("SELECT count(*) FROM sqlite_master"), [(0,)])
