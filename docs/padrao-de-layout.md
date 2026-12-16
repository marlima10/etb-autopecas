# Padrão de layout

Referência para criar ou alterar telas do catálogo ETB. As imagens em [docs/telas/](telas/) orientam a disposição; este documento registra as regras que a implementação segue. Para verificar, execute `python -m tests.e2e.layout`.

## Estrutura da página

Toda página estende `frontend/templates/layouts/base.html` e define dois blocos:

```jinja
{% extends 'layouts/base.html' %}
{% block titulo %}Fornecedores{% endblock %}
{% block conteudo %}…{% endblock %}
```

- O `titulo` aparece na aba do navegador ("Fornecedores · ETB Autopeças") e no `<h1>` do cabeçalho. Use um nome curto, igual ao do menu quando a página for um item dele.
- O layout é fixo: menu lateral (`aside.sidebar`) à esquerda e área de trabalho (`.workspace`) com cabeçalho branco (`header`) e conteúdo (`main`, largura máxima de 1680 px).
- O menu existe só em `base.html`. Para incluir um item, acrescente-o à lista do laço do menu, com rota, rótulo e ícone. Nunca copie o menu para outra página.
- O item ativo recebe `aria-current="page"`. Uma página interna marca o item de origem, como os detalhes da peça marcam Catálogo.

## Menu sem deslocamento

O menu precisa ficar idêntico em todas as páginas, sem piscar ao navegar.

- Cada rótulo fica em `<span class="rotulo" data-rotulo="…">`. Uma cópia invisível em negrito reserva a largura, então o item ativo, em negrito, não muda de tamanho nem desloca os outros.
- No celular o menu vira uma linha com três colunas iguais. Um item novo exige rever essa grade.
- `html { scrollbar-gutter: stable; }` reserva a barra de rolagem: páginas curtas e longas têm a mesma largura útil.

## Arquivos estáticos e fontes

- Referencie estáticos sempre com `url_for('static', filename=…)`. A aplicação acrescenta `?v=<data do arquivo>` e serve essas URLs com cache de um ano. Ao mudar o arquivo, a versão muda.
- Nenhum recurso vem de CDN. Bootstrap, Bootstrap Icons e a fonte Inter estão em `frontend/static/`.
- As duas fontes (Inter e bootstrap-icons) são pré-carregadas e declaradas em `base.html`, com a mesma URL versionada. Não declare `@font-face` em outro arquivo: uma URL diferente baixaria a fonte de novo, sem cache, e o texto piscaria.
- O ícone da aba é `frontend/static/img/favicon.svg`.
- Imagens das peças (`/midias/manual/<id>`) não usam cache longo, porque um identificador pode ser reutilizado depois de uma exclusão.

## Cores e tipografia

Os tokens ficam em `:root`, em `frontend/static/css/global.css`. Use os tokens e não repita os valores.

| Token | Valor | Uso |
| --- | --- | --- |
| `--azul` | `#3039ec` | Ação principal, links, item ativo, ícones de título |
| `--tinta` | `#202653` | Texto e títulos |
| `--suave` | `#64708c` | Texto secundário, ajuda, origem de dados |
| `--linha` | `#d8deea` | Bordas e divisórias |
| `--fundo` | `#f2f5fa` | Fundo da área de trabalho |
| `--lateral` | `clamp(190px, 17vw, 268px)` | Largura do menu no desktop |

- Fonte Inter, com corpo de 1 rem e entrelinha 1,5. Títulos com peso 730 e espaçamento −0,035 em. `h1` e `h2` usam `clamp()` para escalar com a tela.
- Selos de estado: `.pendente` (âmbar) para unidade pendente e `.divergente` (vermelho) para divergência do cadastro ETB. O aviso de conferência pendente usa `.aviso-pendencia`.

## Componentes

| Classe | Uso |
| --- | --- |
| `.painel` | Bloco branco com borda e cantos de 16 px. `.painel.bloco` acrescenta o espaço vertical entre blocos. |
| `.botao` | Botão ou link com aparência de botão. Variantes: `.primario` (ação principal, uma por área) e `.secundario` (ações de apoio). |
| `.modo` | Botão quadrado só com ícone. Exige `aria-label` e `title`. |
| `.barra` | Linha de busca com botões. |
| `.filtros` | Painel recolhível de filtros, aberto quando algum filtro avançado está ativo. |
| `.categorias` / `.categoria` | Grade de categorias. A selecionada usa `.selecionada` e `aria-current`. |
| `.produtos.cartoes` / `.produtos.lista` | Resultados em cartões ou em lista. Cada item é `article.painel.peca`. |
| `.motivos` | Lista dos motivos da correspondência no cartão. |
| `.abas` | Navegação por âncoras do formulário. Rola na horizontal quando não cabe. |
| `.gerais` | Duas colunas: resumo com foto e dados principais. |
| `.campos` / `.campos.tres` | Grade de campos de formulário com duas ou três colunas. `.amplo` ocupa a linha inteira. |
| `.linha` | Linha repetível do formulário (`.linha-ref`, `.linha-aplicacao`) com botão `.remover`. |
| `.galeria` | Grade de fotos e desenhos com legenda. |
| `.table.empilhada` | Tabela que vira blocos no celular. Cada `td` leva `data-rotulo`. |
| `.rodape` | Ações finais do formulário, alinhadas à direita. |
| `.vazio` | Estado vazio com ícone, título, texto e ação. |

Ícones são do Bootstrap Icons local (`<i class="bi bi-…" aria-hidden="true">`). Confira se o ícone existe em `vendor/icons/bootstrap-icons.min.css` antes de usar.

## Larguras

| Faixa | Comportamento |
| --- | --- |
| Acima de 900 px | Menu lateral fixo, campos em duas ou três colunas |
| 701 a 900 px | Categorias em duas colunas, `.campos.tres` em duas colunas |
| Até 700 px | Menu no topo em três colunas iguais, formulários em uma coluna, tabelas `.empilhada` em blocos, lista de peças empilhada |

Nenhuma página pode ter rolagem horizontal em 375, 768, 1024 e 1366 px. Um conteúdo largo rola dentro do próprio componente (`.abas`, `.table-responsive`).

## Acessibilidade e textos

- Textos da interface em português do Brasil.
- Todo campo tem `<label>`. Um campo sem rótulo visível usa `aria-label`, como as unidades das características.
- Rótulos de campos não devem repetir trechos de outros rótulos da mesma tela sem necessidade, porque os testes localizam campos pelo rótulo.
- Mensagens de erro usam `role="alert"`. O foco visível (`:focus-visible`) não pode ser removido.

## Diferenças em relação às telas de referência

A referência mostra elementos ainda fora do escopo: os itens Categorias e Configurações no menu, o sino e o usuário no cabeçalho, o selo de tensão no canto do cartão e o menu "…" do cartão. Inclua-os somente com uma mudança do OpenSpec que os especifique.

## Verificação

- `python -m unittest tests.test_layout`: estáticos versionados em cache, fontes pré-carregadas e menu igual em todas as páginas.
- `python -m tests.e2e.layout`: no Chromium sem internet e com cache, navega pelo menu em quatro larguras. Confere título, item ativo, ausência de rolagem horizontal e de deslocamento de layout, Inter pronta no primeiro quadro, estáticos vindos do cache, menu na mesma posição e nenhum erro 4xx ou de console. Com `ETB_CAPTURAS=<pasta>`, salva uma captura de cada página e largura.
