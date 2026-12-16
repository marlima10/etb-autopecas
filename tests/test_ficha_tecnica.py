import base64
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.app import create_app
from backend.database.connection import RAIZ

# PNG 1x1 válido, gerado com Pillow.
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGM4ESACAAMQAS10/WenAAAAAElFTkSuQmCC")


class FichaTecnica(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.path = Path(pasta.name) / "catalogo.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        self.db.executescript((RAIZ / "db/ETB-modelo.sql").read_text())
        self.db.execute("INSERT INTO produto_etb(id,codigo_etb,nome) VALUES(1,'ETB-01','Peça anterior')")
        self.db.commit()

    def abrir(self):
        return create_app(self.path).test_client()

    def test_migrar_base_com_ou_sem_extensao(self):
        web = self.abrir()
        self.assertIn("Peça anterior", web.get("/catalogo").text)
        self.abrir()
        self.assertEqual(self.db.execute("SELECT count(*) FROM etb_migracao").fetchone()[0], 2)

    def test_base_ja_estendida(self):
        self.db.executescript((RAIZ / "db/002-autopecas.sql").read_text())
        self.abrir()
        self.assertEqual(self.db.execute("SELECT count(*) FROM atributo_manual").fetchone()[0], 0)

    def test_ficha_manual_com_imagens(self):
        web = self.abrir()
        dados = {"codigo_etb": "ETB-02", "nome": "Induzido", "ficha_tecnica": "1",
                 "tensao": "24", "unidade_tensao": "V", "comprimento": "106,5",
                 "montadora": ["Ford"], "modelo": ["F-250"], "aplicacao_texto": ["Versão X"],
                 "foto_principal": (io.BytesIO(PNG), "imagem.png"),
                 "desenhos": (io.BytesIO(PNG), "desenho.png")}
        resposta = web.post("/produtos/novo", data=dados)
        self.assertEqual(resposta.status_code, 303)
        detalhe = self.abrir().get(resposta.location).text
        for trecho in ("24 V", "106,5", "Unidade pendente", "F-250", "Versão X", "Desenho técnico"):
            self.assertIn(trecho, detalhe)
        for ident in (1, 2):
            resposta = web.get(f"/midias/manual/{ident}")
            self.assertEqual(resposta.status_code, 200)
            self.assertTrue(resposta.mimetype.startswith("image/"))
            resposta.close()
        self.assertIn('src="/midias/manual/1"', web.get("/catalogo").text)

    def test_consulta_por_dados_manuais(self):
        web = self.abrir()
        dados = {"codigo_etb": "ETB-02", "nome": "Induzido", "ficha_tecnica": "1",
                 "tensao": "24", "unidade_tensao": "V", "comprimento": "106,5",
                 "montadora": ["Ford"], "modelo": ["F-250"], "aplicacao_texto": ["Versão X"]}
        self.assertEqual(web.post("/produtos/novo", data=dados).status_code, 303)
        for filtros in ({"q":"F-250"}, {"tensao":"24"}, {"montadora":"Ford","modelo":"F-250"}):
            self.assertIn("ETB-02", web.get("/catalogo", query_string=filtros).text)
        self.assertNotIn("ETB-02", web.get("/catalogo?campo=comprimento&medida=106.5").text)

    def midias(self):
        return self.db.execute(
            "SELECT id, tipo, principal, caminho_relativo FROM midia_manual ORDER BY id").fetchall()

    def test_editar_ficha_tecnica_e_galeria(self):
        web = self.abrir()
        resposta = web.post("/produtos/novo", data={
            "codigo_etb": "ETB-03", "nome": "Bobina", "ficha_tecnica": "1",
            "tensao": "12", "unidade_tensao": "V", "laminas": "21",
            "montadora": ["Ford", ""], "modelo": ["", ""], "aplicacao_texto": ["", ""],
            "fotos": [(io.BytesIO(PNG), "a.png"), (io.BytesIO(PNG), "b.png")],
            "desenhos": (io.BytesIO(PNG), "d.png")})
        self.assertEqual(resposta.status_code, 303)
        self.assertEqual([(m[1], m[2]) for m in self.midias()],
                         [("foto", 0), ("foto", 0), ("desenho_tecnico", 0)])
        self.assertEqual(self.db.execute(
            "SELECT montadora, modelo, texto FROM aplicacao_manual").fetchall(), [("Ford", None, None)])
        produto = int(resposta.location.rsplit("/", 1)[1])
        pasta = self.path.parent / "produtos"
        desenho = pasta / self.midias()[2][3]
        self.assertTrue(desenho.is_file())

        # Formulário sem a seção técnica preserva os dados manuais.
        web.post(f"/produtos/{produto}/editar", data={"codigo_etb": "ETB-03", "nome": "Bobina 2"})
        self.assertIn("12 V", web.get(f"/produtos/{produto}").text)

        resposta = web.post(f"/produtos/{produto}/editar", data={
            "codigo_etb": "ETB-03", "nome": "Bobina", "ficha_tecnica": "1",
            "tensao": "24", "unidade_tensao": "V",
            "remover_midia": [str(self.midias()[2][0])], "principal_midia": str(self.midias()[1][0])})
        self.assertEqual(resposta.status_code, 303)
        detalhe = web.get(f"/produtos/{produto}").text
        self.assertIn("24 V", detalhe)
        self.assertNotIn("12 V", detalhe)
        self.assertNotIn("Ford", detalhe)
        self.assertEqual([(m[1], m[2]) for m in self.midias()], [("foto", 0), ("foto", 1)])
        self.assertFalse(desenho.exists())
        self.assertIn(f'value="{self.midias()[1][0]}" checked', web.get(f"/produtos/{produto}/editar").text)

    def test_valores_invalidos_nao_gravam(self):
        web = self.abrir()
        for extra in ({"tensao": "12", "unidade_tensao": "mm"}, {"laminas": "vinte"},
                      {"montadora": ["Ford"], "modelo": []}):
            resposta = web.post("/produtos/novo", data={
                "codigo_etb": "ERR", "nome": "Falha", "ficha_tecnica": "1", **extra})
            self.assertEqual(resposta.status_code, 422, extra)
        self.assertEqual(self.db.execute("SELECT count(*) FROM produto_etb").fetchone()[0], 1)

    def test_conflito_nao_deixa_arquivos(self):
        web = self.abrir()
        web.post("/fornecedores", data={"nome": "A"})
        base = {"nome": "Peça", "ficha_tecnica": "1", "fornecedor_id": ["1"],
                "codigo_original": ["X1"], "variante": [""]}
        self.assertEqual(web.post("/produtos/novo", data={**base, "codigo_etb": "P1"}).status_code, 303)
        resposta = web.post("/produtos/novo", data={
            **base, "codigo_etb": "P2", "fotos": (io.BytesIO(PNG), "a.png")})
        self.assertEqual(resposta.status_code, 409)
        # A recusa ocorre depois de gravar o arquivo: a foto principal não pertence à peça.
        resposta = web.post("/produtos/novo", data={
            "codigo_etb": "P3", "nome": "Peça", "ficha_tecnica": "1", "principal_midia": "999",
            "fotos": (io.BytesIO(PNG), "a.png")})
        self.assertEqual(resposta.status_code, 422)
        pasta = self.path.parent / "produtos"
        self.assertEqual([p for p in pasta.rglob("*") if p.is_file()] if pasta.exists() else [], [])
        self.assertEqual(self.midias(), [])

    def test_evidencias_conferidas_por_origem(self):
        app = create_app(self.path)
        self.db.executescript("""
            INSERT INTO fornecedor VALUES (1,'Origem A');
            INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES(1,1,1,'A');
            INSERT INTO documento VALUES(1,1,'originais/prova.pdf',lower(hex(zeroblob(32))),CURRENT_TIMESTAMP);
            INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,referencia_id,situacao)
                VALUES(1,1,1,9,2,'Trecho',1,'vinculada');
            INSERT INTO atributo_fonte(ocorrencia_id,campo,valor_lido,valor_numerico,unidade,revisado)
                VALUES(1,'tensao','12',12,'V',1),(1,'comprimento','106.5',NULL,NULL,0);
            INSERT INTO aplicacao_fonte(ocorrencia_id,texto,revisado) VALUES(1,'Ford F250',1),(1,'Pendente',0);
            INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo,revisado) VALUES
                (1,'substitui','Bosch','2.339',1),(1,'cap',NULL,'PENDENTE',0);
            INSERT INTO atributo_manual(produto_id,campo,valor,valor_numerico,unidade)
                VALUES(1,'tensao','24',24,'V');
        """)
        self.db.commit()
        from backend.repositories.ficha_tecnica_repository import evidencias
        with app.app_context():
            dados = evidencias(1)
        self.assertEqual([(a["campo"], a["valor_lido"], a["unidade"], a["fornecedor"], a["pagina"],
                           a["posicao"], a["documento"]) for a in dados["atributos"]],
                         [("tensao", "12", "V", "Origem A", 9, 2, "originais/prova.pdf")])
        self.assertEqual([a["texto"] for a in dados["aplicacoes"]], ["Ford F250"])
        self.assertEqual([(c["tipo"], c["codigo"]) for c in dados["codigos"]], [("substitui", "2.339")])

    def test_imagem_invalida_desfaz_cadastro(self):
        web = self.abrir()
        resposta = web.post("/produtos/novo", data={"codigo_etb": "ERR", "nome": "Falha",
            "ficha_tecnica": "1", "fotos": (io.BytesIO(b"arquivo invalido"), "foto.png")})
        self.assertEqual(resposta.status_code, 422)
        self.assertEqual(self.db.execute("SELECT count(*) FROM produto_etb").fetchone()[0], 1)

    def test_pesquisa_respeita_origem_revisao_e_fornecedor(self):
        web = self.abrir()
        self.db.executescript("""
            INSERT INTO fornecedor VALUES (1,'Origem A'),(2,'Origem B');
            INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES(1,1,1,'A'),(2,2,1,'B');
            INSERT INTO documento VALUES(1,1,'originais/prova.pdf',lower(hex(zeroblob(32))),CURRENT_TIMESTAMP);
            INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,referencia_id,situacao)
                VALUES(1,1,1,9,2,'Trecho',1,'vinculada');
            INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo,revisado) VALUES
                (1,'motor_partida','Bosch','0.001',1),(1,'cap',NULL,'PENDENTE',0);
            INSERT INTO atributo_fonte(ocorrencia_id,campo,valor_lido,valor_numerico,unidade,revisado)
                VALUES(1,'tensao','12',12,'V',1);
        """)
        resultado = web.get("/catalogo?q=0001").text
        for trecho in ("ETB-01", "Motor de partida", "Bosch", "0.001", "pág. 9"):
            self.assertIn(trecho, resultado)
        self.assertNotIn("ETB-01", web.get("/catalogo?q=0001&fornecedor=2").text)
        self.assertNotIn("PENDENTE", web.get("/produtos/1").text)
        self.assertIn("ETB-01", web.get("/catalogo?tensao=12").text)
        self.db.execute("UPDATE referencia SET ativo=0 WHERE id=1")
        self.db.commit()
        self.assertNotIn("ETB-01", web.get("/catalogo?q=0001").text)

    def test_detalhes_mostram_evidencias_conferidas(self):
        web = self.abrir()
        self.db.executescript("""
            INSERT INTO fornecedor VALUES (1,'Origem A');
            INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES(1,1,1,'A');
            INSERT INTO documento VALUES(1,1,'originais/prova.pdf',lower(hex(zeroblob(32))),CURRENT_TIMESTAMP);
            INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,referencia_id,situacao)
                VALUES(1,1,1,9,2,'Trecho',1,'vinculada');
            INSERT INTO atributo_fonte(ocorrencia_id,campo,valor_lido,valor_numerico,unidade,revisado)
                VALUES(1,'tensao','12',12,'V',1),(1,'laminas','21',21,NULL,1),(1,'comprimento','999',NULL,NULL,0);
            INSERT INTO aplicacao_fonte(ocorrencia_id,texto,revisado)
                VALUES(1,'Ford F250 F350',1),(1,'Aplicação não conferida',0);
            INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo,revisado) VALUES
                (1,'substitui','Bosch','2.339.305.018',1),(1,'cap',NULL,'PENDENTE',0);
            INSERT INTO atributo_manual(produto_id,campo,valor,valor_numerico,unidade)
                VALUES(1,'tensao','24',24,'V'),(1,'laminas','21',21,NULL);
        """)
        self.db.commit()
        detalhe = web.get("/produtos/1").text
        for trecho in ("Conforme fornecedores", "Origem A", "originais/prova.pdf", "pág. 9", "pos. 2",
                       "Substitui", "Bosch", "2.339.305.018", "Ford F250 F350", "24 V", "12 V",
                       "3 itens aguardando conferência"):
            self.assertIn(trecho, detalhe)
        # Só a tensão diverge do cadastro ETB; as lâminas coincidem.
        self.assertEqual(detalhe.count("Diverge do cadastro ETB"), 1)
        for oculto in ("PENDENTE", "999", "Aplicação não conferida"):
            self.assertNotIn(oculto, detalhe)
        self.db.execute("UPDATE referencia SET ativo=0 WHERE id=1")
        self.db.commit()
        detalhe = web.get("/produtos/1").text
        self.assertNotIn("Origem A", detalhe)
        self.assertNotIn("aguardando conferência", detalhe)



class Divergencia(unittest.TestCase):
    def test_regra_de_divergencia(self):
        from backend.services.ficha_tecnica_service import divergente

        manual = {"valor": "106,5", "unidade": None}
        self.assertFalse(divergente(None, "12", "V"))
        self.assertFalse(divergente(manual, "106.5", "mm"))  # unidade pendente no cadastro
        self.assertTrue(divergente(manual, "106", None))
        self.assertTrue(divergente({"valor": "24", "unidade": "V"}, "24", "mm"))
        self.assertFalse(divergente({"valor": "24", "unidade": "V"}, "24", "V"))

    def test_unidade_pendente_na_fonte(self):
        from backend.services.ficha_tecnica_service import atributos_das_fontes

        fontes = [{"campo": "comprimento", "valor_lido": "106.5", "unidade": None},
                  {"campo": "laminas", "valor_lido": "29", "unidade": None},
                  {"campo": "tensao", "valor_lido": "12", "unidade": "V"}]
        marcas = [a["unidade_pendente"] for a in atributos_das_fontes([], fontes)]
        self.assertEqual(marcas, [True, False, False])
