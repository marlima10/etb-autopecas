"""Consulta técnica: motivos da busca, colisões de chave e filtros (tarefa 3.1)."""

import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.app import create_app

# Duas origens sintéticas, cada uma vinculada a uma ficha diferente.
FONTES = """
INSERT INTO fornecedor VALUES (1,'Origem A'),(2,'Origem B');
INSERT INTO produto_etb(id,codigo_etb,nome) VALUES
    (1,'ZM-4382','Induzido doze'),(2,'ETB-4010','Induzido vinte e quatro'),(3,'ETB-9','Sem fonte');
INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES
    (1,1,1,'ZM 4-382'),(2,2,1,'B-1'),(3,2,2,'4010');
INSERT INTO documento VALUES
    (1,1,'a.pdf',lower(hex(zeroblob(32))),CURRENT_TIMESTAMP),
    (2,2,'b.pdf',lower(hex(randomblob(32))),CURRENT_TIMESTAMP);
INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,referencia_id,situacao)
    VALUES (1,1,1,9,2,'Trecho A',1,'vinculada'),(2,2,2,4,1,'Trecho B',3,'vinculada');
INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo,revisado) VALUES
    (1,'motor_partida','Bosch','0.001.108.183',1),
    (1,'substitui','Bosch','2.339.305.018',1),
    (1,'cap',NULL,'ZM 4-382.91',0),
    (2,'original','Bosch','0001-108-183',1);
INSERT INTO atributo_fonte(ocorrencia_id,campo,valor_lido,valor_numerico,unidade,revisado) VALUES
    (1,'tensao','12',12,'V',1),(2,'tensao','24',24,'V',1),(2,'comprimento','337',337,'mm',1),
    (1,'comprimento','106.5',NULL,NULL,1);
INSERT INTO aplicacao_fonte(ocorrencia_id,texto,montadora,modelo,revisado) VALUES
    (1,'CHEVROLET: Tracker','Chevrolet','Tracker',1),(2,'SCANIA IF',NULL,NULL,1),
    (1,'Fiat Ducato',NULL,NULL,0);
"""


class BuscaTecnica(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.path = Path(pasta.name) / "catalogo.db"
        self.web = create_app(self.path).test_client()
        db = sqlite3.connect(self.path)
        db.executescript(FONTES)
        db.close()

    def buscar(self, **filtros) -> str:
        resposta = self.web.get("/catalogo", query_string=filtros)
        self.assertEqual(resposta.status_code, 200)
        return resposta.text

    def codigos(self, **filtros) -> list[str]:
        return re.findall(r'<span class="codigo">([^<]+)</span>', self.buscar(**filtros))

    def test_motivos_do_codigo_relacionado(self):
        html = self.buscar(q="0001108183")
        self.assertEqual(self.codigos(q="0001108183"), ["ZM-4382", "ETB-4010"])
        for trecho in ("Motor de partida", "Bosch 0.001.108.183", "Origem A", "pág. 9",
                       "Original", "Bosch 0001-108-183", "Origem B", "pág. 4"):
            self.assertIn(trecho, html)

    def test_substituicao_sem_inversao(self):
        html = self.buscar(q="2.339.305.018")
        self.assertEqual(self.codigos(q="2339305018"), ["ZM-4382"])
        self.assertIn("Substitui: Bosch 2.339.305.018", html)
        self.assertNotIn("Substituíd", html)

    def test_codigo_nao_conferido_nao_encontra(self):
        self.assertEqual(self.codigos(q="ZM4382.91"), [])

    def test_varios_motivos_na_mesma_ficha(self):
        html = self.buscar(q="ZM 4-382")
        self.assertEqual(self.codigos(q="ZM 4-382"), ["ZM-4382"])
        self.assertIn("Referência ZM 4-382 · Origem A", html)

    def test_fornecedor_restringe_a_mesma_origem(self):
        # A ficha 1 tem referência da Origem B, mas o código relacionado veio da Origem A.
        self.assertEqual(self.codigos(q="0001108183", fornecedor="2"), ["ETB-4010"])
        self.assertEqual(self.codigos(tensao="12", fornecedor="2"), [])
        self.assertEqual(self.codigos(tensao="12", fornecedor="1"), ["ZM-4382"])

    def test_filtro_de_tensao(self):
        self.assertEqual(self.codigos(tensao="24"), ["ETB-4010"])
        self.assertEqual(self.codigos(tensao="12"), ["ZM-4382"])
        self.assertIn("24 V", self.buscar(tensao="24"))

    def test_filtro_de_medida_exige_unidade(self):
        self.assertEqual(self.codigos(campo="comprimento", medida="337"), ["ETB-4010"])
        self.assertEqual(self.codigos(campo="comprimento", medida="106,5"), [])

    def test_aplicacoes(self):
        self.assertEqual(self.codigos(montadora="chevrolet", modelo="Tracker"), ["ZM-4382"])
        self.assertEqual(self.codigos(montadora="Scania"), [])  # sem associação confirmada
        html = self.buscar(q="scania")
        self.assertEqual(self.codigos(q="scania"), ["ETB-4010"])
        self.assertIn("Aplicação: SCANIA IF · Origem B, pág. 4", html)
        self.assertEqual(self.codigos(q="Ducato"), [])  # aplicação não conferida

    def test_filtro_numerico_invalido(self):
        html = self.buscar(tensao="doze")
        self.assertIn("Informe a tensão em número", html)
        self.assertEqual(self.codigos(tensao="doze"), [])

    def test_colisao_de_chave_mantem_fichas_separadas(self):
        db = sqlite3.connect(self.path)
        db.executescript("""
            INSERT INTO produto_etb(id,codigo_etb,nome) VALUES (4,'ETB-X','Outra ficha');
            INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES (4,1,4,'X');
            INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,
                                   referencia_id,situacao)
                VALUES (3,1,1,10,1,'Trecho C',4,'vinculada');
            INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo,revisado)
                VALUES (3,'citada','Bosch','2339-305-018',1);
        """)
        db.close()
        html = self.buscar(q="2339305018")
        self.assertEqual(self.codigos(q="2339305018"), ["ZM-4382", "ETB-X"])
        self.assertIn("Bosch 2339-305-018", html)
        self.assertIn("Bosch 2.339.305.018", html)
