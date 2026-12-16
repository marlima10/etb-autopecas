"""Exercita os recortes em uma simulação isolada, sem aprovar dados reais."""

import json
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Fichas(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        for nome in ("ETB-modelo.sql", "002-autopecas.sql"):
            arq = ROOT / "db" / nome
            self.assertTrue(arq.exists(), f"Extensão ausente: {nome}")
            self.db.executescript(arq.read_text(encoding="utf-8"))
        self.fichas = json.loads((ROOT / "amostras/recortes.json").read_text(encoding="utf-8"))["fichas"]
        for f in self.fichas:
            i = f["print"]
            q = self.db.execute
            q("INSERT INTO fornecedor VALUES (?,?)", (i, f"Simulação {i}"))
            q("INSERT INTO produto_etb(id,codigo_etb,nome) VALUES (?,?,?)",
              (i, f"TESTE-{i}", f"Exemplo {i}"))
            q("INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES (?,?,?,?)",
              (i,i,i,f["codigo_lido"]))
            q("INSERT INTO documento(id,fornecedor_id,caminho_relativo,sha256) VALUES (?,?,?,?)",
              (i,i,f"exemplo-{i}.pdf",str(i)*64))
            q("INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,codigo_lido) VALUES (?,?,?,1,1,?,?)",
              (i,i,i,json.dumps(f,ensure_ascii=False),f["codigo_lido"]))
            for c in f["codigos"]:
                q("INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo) VALUES (?,?,?,?)",
                  (i,c["tipo"],c["marca"],c["codigo"]))
            for a in f["atributos"]:
                q("INSERT INTO atributo_fonte(ocorrencia_id,campo,valor_lido,unidade) VALUES (?,?,?,?)",
                  (i,a["campo"],a["valor_lido"],a["unidade"]))
            for texto in f["aplicacoes"]:
                q("INSERT INTO aplicacao_fonte(ocorrencia_id,texto) VALUES (?,?)",(i,texto))

    def aprovar_simulacao(self):
        self.db.execute("UPDATE codigo_fonte SET revisado=1")
        self.db.execute("UPDATE ocorrencia SET situacao='vinculada', referencia_id=id")

    def busca(self, chave):
        return self.db.execute(
            "SELECT DISTINCT produto_id,tipo FROM busca_codigos WHERE chave=?", (chave,)
        ).fetchall()

    def test_pendentes_nao_sugerem_vinculos(self):
        self.assertEqual(self.busca("2339305018"), [])
        self.assertTrue(all(f["codigo_etb"] is None for f in self.fichas))

    def test_motivos_distintos(self):
        self.aprovar_simulacao()
        self.assertEqual(self.busca("0001108183"), [(1,"motor_partida")])
        self.assertEqual(self.busca("2339305018"), [(1,"substitui")])
        self.assertEqual(self.busca("438291"), [(1,"cap")])
        self.assertEqual(self.busca("6033AD1258"), [(2,"citada")])
        self.assertEqual(self.busca("BB2004014975"), [(3,"original")])

    def test_tres_originais_sem_substituicao_inventada(self):
        self.aprovar_simulacao()
        for codigo in ("MD619164","233100M210","M106X57671"):
            self.assertEqual(self.busca(codigo), [(4,"original")])
        self.assertEqual(self.busca("MITSUBISHI"), [])

    def test_unidade_ausente(self):
        self.assertEqual(self.db.execute(
            "SELECT valor_lido,unidade FROM atributo_fonte WHERE ocorrencia_id=4 AND campo='comprimento'"
        ).fetchone(), ("106.5",None))

    def test_filtrar_so_fatos_conferidos(self):
        self.aprovar_simulacao()
        self.db.execute("UPDATE codigo_fonte SET revisado=0 WHERE tipo='substitui'")
        self.assertEqual(self.busca("2339305018"), [])
        self.db.execute("UPDATE referencia SET ativo=0 WHERE id=1")
        self.assertEqual(self.busca("0001108183"), [])

    def test_codigos_colidentes_permanecem_distintos(self):
        self.aprovar_simulacao()
        self.db.execute("INSERT INTO codigo_fonte(ocorrencia_id,tipo,codigo,revisado) VALUES(3,'original','MD-619.164',1)")
        self.assertCountEqual(self.busca("MD619164"), [(3,"original"),(4,"original")])
