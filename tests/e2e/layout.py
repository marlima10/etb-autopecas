"""Smoke test do layout no Chromium: menu estável, sem piscar, em várias larguras.

Execute com ``python -m tests.e2e.layout``. Defina ``ETB_CAPTURAS`` com uma pasta para
salvar capturas de cada página e largura.
"""

import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from tests.e2e.navegador import carregar_amostras, servidor

PAGINAS = (("Catálogo", "Catálogo de peças"), ("Cadastro", "Cadastro de peça"),
           ("Fornecedores", "Fornecedores"))
LARGURAS = (1366, 1024, 768, 375)

# Registra deslocamentos de layout e a fonte de texto no quadro anterior à primeira pintura.
SONDA = """
window.__sonda = {deslocamentos: 0};
new PerformanceObserver(l => l.getEntries().forEach(e => {
  if (!e.hadRecentInput) window.__sonda.deslocamentos += e.value;
})).observe({type: 'layout-shift', buffered: true});
document.addEventListener('DOMContentLoaded', () => requestAnimationFrame(() => {
  window.__sonda.inter = document.fonts.check('16px Inter');
}));
"""

MEDIR = """() => {
  const caixa = e => { const b = e.getBoundingClientRect();
    return [b.x, b.y, b.width, b.height].map(Math.round).join(','); };
  const estaticos = performance.getEntriesByType('resource')
    .filter(e => e.name.includes('/static/'));
  return {
    sonda: window.__sonda,
    menu: caixa(document.querySelector('.sidebar')),
    links: [...document.querySelectorAll('.sidebar nav a')].map(caixa),
    ativo: [...document.querySelectorAll('.sidebar nav a[aria-current="page"]')]
      .map(a => a.textContent.trim()),
    baixados: estaticos.filter(e => e.transferSize > 0).map(e => e.name),
    estouro: document.documentElement.scrollWidth > innerWidth,
  };
}"""


@contextmanager
def navegador_com_cache():
    """Chromium sem internet e com cache HTTP ligado.

    Interceptar rotas desliga o cache do Playwright, então o bloqueio externo fica no
    resolvedor de nomes: só 127.0.0.1 é alcançável.
    """
    with tempfile.TemporaryDirectory() as pasta, sync_playwright() as pw:
        executavel = os.environ.get("ETB_CHROMIUM") or shutil.which("google-chrome")
        browser = pw.chromium.launch(
            executable_path=executavel,
            args=["--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"],
        )
        pagina = browser.new_page()
        externos, erros = [], []
        pagina.on("request", lambda r: urlsplit(r.url).hostname not in ("127.0.0.1", None)
                  and externos.append(r.url))
        pagina.on("pageerror", lambda erro: erros.append(str(erro)))
        yield pagina, Path(pasta)
        browser.close()
        assert not externos, externos
        assert not erros, erros


def navegar(pagina, rotulo):
    pagina.get_by_role("link", name=rotulo, exact=True).click()
    pagina.wait_for_load_state("networkidle")
    return pagina.evaluate(MEDIR)


def aceite_layout():
    capturas = os.environ.get("ETB_CAPTURAS")
    with navegador_com_cache() as (pagina, pasta):
        banco = pasta / "layout.db"
        carregar_amostras(banco)
        pagina.add_init_script(SONDA)
        falhas = []
        pagina.on("response", lambda r: r.status >= 400 and falhas.append(f"{r.status} {r.url}"))
        pagina.on("console", lambda m: m.type == "error" and falhas.append(m.text))
        with servidor(banco) as url:
            for largura in LARGURAS:
                pagina.set_viewport_size({"width": largura, "height": 800})
                pagina.goto(url)  # primeira carga: preenche o cache
                pagina.wait_for_load_state("networkidle")
                menus = set()
                for rotulo, titulo in PAGINAS * 2:
                    medida = navegar(pagina, rotulo)
                    contexto = f"{rotulo} em {largura}px"
                    expect(pagina.get_by_role("heading", level=1)).to_have_text(titulo)
                    assert medida["ativo"] == [rotulo], (contexto, medida["ativo"])
                    assert not medida["estouro"], f"rolagem horizontal: {contexto}"
                    assert medida["sonda"]["deslocamentos"] == 0, (contexto, medida["sonda"])
                    assert medida["sonda"]["inter"], f"Inter ausente no 1º quadro: {contexto}"
                    assert not medida["baixados"], (contexto, medida["baixados"])
                    menus.add((medida["menu"], tuple(medida["links"])))
                    if capturas:
                        destino = Path(capturas) / f"{largura}-{rotulo.lower()}.png"
                        destino.parent.mkdir(parents=True, exist_ok=True)
                        pagina.screenshot(path=destino)
                # O menu ocupa exatamente o mesmo lugar em todas as páginas.
                assert len(menus) == 1, (largura, menus)
                if largura <= 700:
                    alturas = {link.split(",")[1] for link in next(iter(menus))[1]}
                    assert len(alturas) == 1, f"menu do celular fora de uma linha: {alturas}"
        assert not falhas, falhas


if __name__ == "__main__":
    aceite_layout()
    print("Smoke test de layout concluído.")
