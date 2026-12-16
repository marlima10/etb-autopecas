"""Aceite em Chromium com acesso restrito ao servidor de teste local."""

import multiprocessing
import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def servir(banco, canal):
    from werkzeug.serving import make_server

    from backend.app import create_app

    servidor = make_server("127.0.0.1", 0, create_app(banco))
    canal.send(servidor.server_port)
    canal.close()
    servidor.serve_forever()


@contextmanager
def servidor(banco):
    ctx = multiprocessing.get_context("spawn")
    leitura, escrita = ctx.Pipe(False)
    processo = ctx.Process(target=servir, args=(banco, escrita))
    processo.start()
    escrita.close()
    try:
        assert leitura.poll(15), "Servidor de teste não iniciou."
        yield f"http://127.0.0.1:{leitura.recv()}"
    finally:
        leitura.close()
        processo.terminate()
        processo.join()


def preencher_ficha(pagina, codigo, nome, fornecedor, referencia):
    pagina.get_by_role("link", name="Cadastro", exact=True).click()
    pagina.get_by_label("Código ETB").fill(codigo)
    pagina.get_by_label("Nome da peça").fill(nome)
    pagina.get_by_role("combobox", name="Categoria", exact=True).fill("Induzidos")
    pagina.get_by_role("combobox", name="Fornecedor", exact=True).select_option(label=fornecedor)
    pagina.get_by_label("Código original").fill(referencia)


def outra_referencia(pagina, fornecedor, codigo):
    pagina.get_by_role("button", name="Adicionar referência").click()
    linha = pagina.locator(".linha-ref").last
    linha.get_by_role("combobox").select_option(label=fornecedor)
    linha.get_by_label("Código original").fill(codigo)


@contextmanager
def navegador():
    """Abre o Chromium bloqueando qualquer endereço fora do servidor local."""
    with tempfile.TemporaryDirectory() as pasta, sync_playwright() as pw:
        executavel = os.environ.get("ETB_CHROMIUM") or shutil.which("google-chrome")
        browser = pw.chromium.launch(executable_path=executavel)
        pagina = browser.new_page()
        externos = []
        erros = []
        pagina.on("pageerror", lambda erro: erros.append(str(erro)))

        def rede(rota):
            if urlsplit(rota.request.url).hostname == "127.0.0.1":
                rota.continue_()
            else:
                externos.append(rota.request.url)
                rota.abort()

        pagina.route("**/*", rede)
        yield pagina, Path(pasta)
        browser.close()
        assert not externos, externos
        assert not erros, erros


def imagens_carregadas(pagina):
    return pagina.evaluate(
        "[...document.querySelectorAll('main img')].every(i => i.complete && i.naturalWidth > 0)"
    )


def aceite():
    with navegador() as (pagina, pasta):
        banco = pasta / "teste.db"
        with servidor(banco) as url:
            pagina.goto(url)
            expect(pagina.get_by_text("Seu catálogo está vazio")).to_be_visible()
            pagina.get_by_role("link", name="Fornecedores").click()
            for empresa in ("Fornecedor A", "Fornecedor B"):
                pagina.get_by_label("Nome do fornecedor").fill(empresa)
                pagina.get_by_role("button", name="Salvar fornecedor").click()
            preencher_ficha(pagina, "ETB-0001", "Induzido de teste", "Fornecedor A", "00127")
            outra_referencia(pagina, "Fornecedor B", "B-904")
            pagina.get_by_role("button", name="Salvar peça").click()
            pagina.get_by_role("link", name="Editar peça").click()
            pagina.get_by_label("Descrição").fill("Descrição atualizada")
            pagina.get_by_role("button", name="Salvar peça").click()
            expect(pagina.get_by_text("Descrição atualizada")).to_be_visible()
        with servidor(banco) as url:
            pagina.goto(url)
            busca = pagina.get_by_role("searchbox")
            busca.fill("00127")
            busca.press("Enter")
            expect(pagina.get_by_text("ETB-0001")).to_be_visible()
            pagina.get_by_role("link", name="Lista", exact=True).click()
            expect(busca).to_have_value("00127")
            pagina.get_by_role("link", name="Ver detalhes").click()
            expect(pagina.get_by_text("Descrição atualizada")).to_be_visible()
            expect(pagina.get_by_text("00127", exact=True)).to_be_visible()
            expect(pagina.get_by_text("B-904", exact=True)).to_be_visible()

            preencher_ficha(pagina, "ETB-0001", "Outra ficha", "Fornecedor B", "LIVRE")
            pagina.get_by_role("button", name="Salvar peça").click()
            expect(pagina.get_by_role("alert")).to_contain_text("ETB-0001")
            pagina.get_by_label("Código ETB").fill("ETB-0002")
            outra_referencia(pagina, "Fornecedor A", "00127")
            pagina.get_by_role("button", name="Salvar peça").click()
            expect(pagina.get_by_role("alert")).to_contain_text("00127")
            pagina.get_by_role("link", name="Catálogo", exact=True).click()
            busca.fill("LIVRE")
            busca.press("Enter")
            expect(pagina.get_by_text("Nenhuma peça encontrada")).to_be_visible()
            pagina.get_by_role("link", name="Limpar filtros").click()

            preencher_ficha(pagina, "ETB-0002", "Segundo induzido", "Fornecedor B", "00127")
            pagina.get_by_role("button", name="Salvar peça").click()
            pagina.get_by_role("link", name="Catálogo", exact=True).click()
            busca.fill("00127")
            busca.press("Enter")
            expect(pagina.get_by_text("2 peças encontradas")).to_be_visible()
            pagina.get_by_role("button", name="Filtros", exact=True).click()
            pagina.get_by_role("combobox", name="Fornecedor").select_option(label="Fornecedor B")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("1 peça encontrada")).to_be_visible()
            expect(pagina.get_by_text("ETB-0002")).to_be_visible()
            pagina.get_by_role("link", name="Induzidos", exact=True).click()
            busca.fill("gundo")
            busca.press("Enter")
            expect(pagina.get_by_text("ETB-0002")).to_be_visible()

            preencher_ficha(pagina, "ETB-0003", "Terceira ficha", "Fornecedor B", "00127")
            pagina.get_by_label("Variante").fill("Curta")
            pagina.get_by_role("button", name="Salvar peça").click()
            expect(pagina.get_by_text("Curta", exact=True)).to_be_visible()
            pagina.set_viewport_size({"width": 375, "height": 812})
            pagina.get_by_role("link", name="Catálogo", exact=True).click()
            assert pagina.evaluate("document.documentElement.scrollWidth <= innerWidth")


def registrar_evidencias(banco):
    """Simula uma origem sintética conferida pelo assistente, fora da interface."""
    import sqlite3

    conexao = sqlite3.connect(banco)
    conexao.executescript("""
        INSERT INTO fornecedor (id, nome) VALUES (90, 'Fornecedor sintético');
        INSERT INTO referencia (id, fornecedor_id, produto_id, codigo_original)
            VALUES (90, 90, 1, 'SINT-1');
        INSERT INTO documento VALUES
            (90, 90, 'sintetico/teste.pdf', lower(hex(zeroblob(32))), CURRENT_TIMESTAMP);
        INSERT INTO ocorrencia (id, fornecedor_id, documento_id, pagina, posicao, texto_original,
                                referencia_id, situacao)
            VALUES (90, 90, 90, 3, 1, 'Trecho sintético', 90, 'vinculada');
        INSERT INTO atributo_fonte (ocorrencia_id, campo, valor_lido, valor_numerico, unidade,
                                    revisado)
            VALUES (90, 'tensao', '12', 12, 'V', 1);
        INSERT INTO codigo_fonte (ocorrencia_id, tipo, marca, codigo, revisado)
            VALUES (90, 'substitui', 'Bosch', '2.339.305.018', 1),
                   (90, 'cap', NULL, 'NAO-CONFERIDO', 0);
    """)
    conexao.close()


def aceite_ficha_tecnica():
    from PIL import Image

    with navegador() as (pagina, pasta):
        banco = pasta / "teste.db"
        foto, desenho = pasta / "foto.png", pasta / "desenho.png"
        Image.new("RGB", (64, 48), (180, 90, 30)).save(foto)
        Image.new("RGB", (64, 48), (30, 60, 160)).save(desenho)
        outra = pasta / "outra.png"
        Image.new("RGB", (64, 48), (40, 140, 90)).save(outra)
        with servidor(banco) as url:
            pagina.goto(url)
            pagina.get_by_role("link", name="Cadastro", exact=True).click()
            pagina.get_by_label("Código ETB").fill("ETB-4010")
            pagina.get_by_label("Nome da peça").fill("Induzido técnico")
            pagina.get_by_label("Tensão", exact=True).fill("24")
            pagina.get_by_role("combobox", name="Unidade de tensão").select_option("V")
            pagina.get_by_label("Comprimento", exact=True).fill("106,5")
            pagina.get_by_label("Lâminas").fill("21")
            pagina.get_by_label("Montadora").fill("Scania")
            pagina.get_by_role("button", name="Adicionar aplicação").click()
            pagina.locator(".linha-aplicacao").last.get_by_label("Trecho da aplicação").fill(
                "Nissan, Toyota, F-1000"
            )
            pagina.get_by_label("Nova foto principal").set_input_files(foto)
            pagina.get_by_label("Outras fotos").set_input_files(outra)
            pagina.get_by_label("Desenhos técnicos").set_input_files(desenho)
            pagina.get_by_role("button", name="Salvar peça").click()
            expect(pagina.get_by_text("24 V", exact=True)).to_be_visible()
            expect(pagina.get_by_text("Unidade pendente")).to_be_visible()
            expect(pagina.get_by_text("Nissan, Toyota, F-1000")).to_be_visible()
            expect(pagina.get_by_text("Desenho técnico", exact=True)).to_be_visible()
            expect(pagina.get_by_text("Foto · principal")).to_have_count(1)
            expect(pagina.get_by_text("Foto", exact=True)).to_have_count(1)
            assert imagens_carregadas(pagina)
        registrar_evidencias(banco)
        with servidor(banco) as url:
            pagina.goto(url)
            expect(pagina.get_by_role("img", name="Foto de Induzido técnico")).to_be_visible()
            assert imagens_carregadas(pagina)
            pagina.get_by_role("link", name="Ver detalhes").click()
            expect(pagina.get_by_text("Diverge do cadastro ETB")).to_have_count(1)
            expect(pagina.get_by_text("Substitui", exact=True)).to_be_visible()
            expect(pagina.get_by_text("sintetico/teste.pdf · pág. 3 · pos. 1").first).to_be_visible()
            expect(pagina.get_by_text("1 item aguardando conferência", exact=False)).to_be_visible()
            expect(pagina.get_by_text("NAO-CONFERIDO")).to_have_count(0)
            pagina.get_by_role("link", name="Editar peça").click()
            expect(pagina.get_by_label("Tensão", exact=True)).to_have_value("24")
            pagina.locator("figure", has_text="Desenho técnico").get_by_label("Remover").check()
            pagina.get_by_role("button", name="Salvar peça").click()
            expect(pagina.get_by_text("Desenho técnico", exact=True)).to_have_count(0)
            expect(pagina.get_by_text("Foto · principal")).to_be_visible()
            # Trocar a foto principal pela outra foto e conferir o cartão do catálogo.
            principal = pagina.locator(".foto-principal").get_attribute("src")
            pagina.get_by_role("link", name="Editar peça").click()
            pagina.get_by_role("radio", name="Foto principal", checked=False).first.check()
            pagina.get_by_role("button", name="Salvar peça").click()
            nova = pagina.locator(".foto-principal").get_attribute("src")
            assert nova != principal, (nova, principal)
            pagina.get_by_role("link", name="Catálogo", exact=True).click()
            assert pagina.get_by_role("img", name="Foto de Induzido técnico").get_attribute("src") == nova
            pagina.get_by_role("link", name="Ver detalhes").click()
            pagina.set_viewport_size({"width": 375, "height": 812})
            pagina.get_by_role("link", name="Editar peça").click()
            assert pagina.evaluate("document.documentElement.scrollWidth <= innerWidth")

            pagina.set_viewport_size({"width": 1280, "height": 900})
            pagina.get_by_role("link", name="Catálogo", exact=True).click()
            busca = pagina.get_by_role("searchbox")
            busca.fill("2339305018")
            busca.press("Enter")
            expect(pagina.get_by_text("1 peça encontrada")).to_be_visible()
            expect(pagina.get_by_text("Substitui: Bosch 2.339.305.018")).to_be_visible()
            pagina.get_by_role("link", name="Limpar filtros").click()
            pagina.get_by_role("button", name="Filtros", exact=True).click()
            # A fonte conferida informa 12 V: a ficha aparece pela fonte, apesar do cadastro em 24 V.
            pagina.get_by_label("Tensão (V)").fill("12")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("1 peça encontrada")).to_be_visible()
            pagina.get_by_label("Tensão (V)").fill("36")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("Nenhuma peça encontrada")).to_be_visible()
            pagina.get_by_label("Tensão (V)").fill("24")
            pagina.get_by_label("Montadora").fill("scania")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("ETB-4010")).to_be_visible()
            pagina.get_by_label("Montadora").fill("")
            pagina.get_by_role("combobox", name="Característica").select_option("comprimento")
            pagina.get_by_label("Valor", exact=True).fill("106,5")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("Nenhuma peça encontrada")).to_be_visible()


def carregar_amostras(banco):
    """Grava os quatro recortes como origens sintéticas conferidas, só no banco de teste."""
    import json
    import sqlite3

    from backend.app import create_app
    from backend.services.ficha_tecnica_service import CARACTERISTICAS, numero

    create_app(banco)  # cria o esquema e aplica as migrações
    contagens = {c.campo for c in CARACTERISTICAS if c.contagem}
    raiz = Path(__file__).resolve().parents[2]
    fichas = json.loads((raiz / "amostras/recortes.json").read_text("utf-8"))["fichas"]
    db = sqlite3.connect(banco)
    q = db.execute
    for f in fichas:
        i = f["print"]
        q("INSERT INTO fornecedor VALUES (?,?)", (i, f"Simulação {i}"))
        q("INSERT INTO produto_etb(id,codigo_etb,nome) VALUES (?,?,?)", (i, f"TESTE-{i}", f"Exemplo {i}"))
        q("INSERT INTO referencia(id,fornecedor_id,produto_id,codigo_original) VALUES (?,?,?,?)",
          (i, i, i, f["codigo_lido"]))
        q("INSERT INTO documento(id,fornecedor_id,caminho_relativo,sha256) VALUES (?,?,?,?)",
          (i, i, f"simulacao/exemplo-{i}.pdf", str(i) * 64))
        q("""INSERT INTO ocorrencia(id,fornecedor_id,documento_id,pagina,posicao,texto_original,
                                    referencia_id,situacao) VALUES (?,?,?,1,1,?,?,'vinculada')""",
          (i, i, i, f["codigo_lido"], i))
        for c in f["codigos"]:
            q("INSERT INTO codigo_fonte(ocorrencia_id,tipo,marca,codigo,revisado) VALUES (?,?,?,?,1)",
              (i, c["tipo"], c["marca"], c["codigo"]))
        for a in f["atributos"]:
            # Número só com unidade conhecida ou contagem, como na conferência.
            valor = numero(a["valor_lido"]) if a["unidade"] or a["campo"] in contagens else None
            q("""INSERT INTO atributo_fonte(ocorrencia_id,campo,valor_lido,valor_numerico,unidade,
                                            revisado) VALUES (?,?,?,?,?,1)""",
              (i, a["campo"], a["valor_lido"], valor, a["unidade"]))
        for texto in f["aplicacoes"]:
            q("INSERT INTO aplicacao_fonte(ocorrencia_id,texto,revisado) VALUES (?,?,1)", (i, texto))
    db.commit()
    db.close()


def aceite_amostras():
    with navegador() as (pagina, pasta):
        banco = pasta / "amostras.db"
        carregar_amostras(banco)
        with servidor(banco) as url:
            pagina.goto(url)
            busca = pagina.get_by_role("searchbox")

            def procurar(texto):
                busca.fill(texto)
                busca.press("Enter")

            # Filtro por tensão: só o exemplo de 24 V.
            pagina.get_by_role("button", name="Filtros", exact=True).click()
            pagina.get_by_label("Tensão (V)").fill("24")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("1 peça encontrada")).to_be_visible()
            expect(pagina.get_by_text("TESTE-3", exact=True)).to_be_visible()
            pagina.get_by_label("Tensão (V)").fill("12")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("3 peças encontradas")).to_be_visible()
            pagina.get_by_role("link", name="Limpar filtros").click()

            # Motor relacionado e substituição, com motivos distintos e sem inversão.
            procurar("0001108183")
            expect(pagina.get_by_text("Motor de partida: BOSCH 0.001.108.183")).to_be_visible()
            procurar("2339305018")
            expect(pagina.get_by_text("Substitui: BOSCH 2.339.305.018")).to_be_visible()
            expect(pagina.get_by_text("Substituíd")).to_have_count(0)
            expect(pagina.get_by_text("TESTE-1", exact=True)).to_have_count(1)
            # Referência citada sem função explícita e três originais.
            procurar("6033AD1258")
            expect(pagina.get_by_text("Citada: BOSCH 6033AD1258")).to_be_visible()
            procurar("M106X57671")
            expect(pagina.get_by_text("TESTE-4", exact=True)).to_be_visible()

            # Medida incompleta e aplicação parcial na ficha do 914004.
            pagina.get_by_role("link", name="Ver detalhes").click()
            linha = pagina.get_by_role("row").filter(has_text="Comprimento")
            expect(linha).to_contain_text("106.5")
            expect(linha).to_contain_text("Unidade pendente")
            expect(linha).not_to_contain_text("mm")
            expect(pagina.get_by_text("Nissan, Toyota, Mitsubishi, John Deere, F-1000")).to_be_visible()
            pagina.get_by_role("link", name="Catálogo", exact=True).click()
            pagina.get_by_role("button", name="Filtros", exact=True).click()
            pagina.get_by_label("Montadora").fill("Nissan")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("Nenhuma peça encontrada")).to_be_visible()
            pagina.get_by_label("Montadora").fill("")
            pagina.get_by_role("combobox", name="Característica").select_option("comprimento")
            pagina.get_by_label("Valor", exact=True).fill("106.5")
            pagina.get_by_role("button", name="Aplicar filtros").click()
            expect(pagina.get_by_text("Nenhuma peça encontrada")).to_be_visible()


if __name__ == "__main__":
    aceite()
    aceite_ficha_tecnica()
    aceite_amostras()
    print("Aceite em navegador concluído.")
