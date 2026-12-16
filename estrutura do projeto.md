# Estrutura do projeto

**ETB Autopeças · Catálogo local**

A ETB terá uma única aplicação Flask para cadastrar e consultar peças de vários fornecedores. O front-end e o back-end ficam em diretórios separados, servidos pelo mesmo processo. O navegador acessa a aplicação em `http://127.0.0.1:5000`. Após a instalação, as telas devem funcionar sem internet.

**Decisão de escopo** — A importação dos catálogos PDF e a conferência dos dados extraídos pertencem ao fluxo do Claude ou do Codex. A interface web não terá menu, botão, histórico, fila de revisão ou rota HTTP para importar PDFs. O cadastro continuará permitindo editar fotos e desenhos das peças.

## 1. O que já existe

| Local no projeto inicial | Conteúdo |
|---|---|
| `README.md`, `AGENTS.md` e `ESPECIFICACAO.md` | Instruções de desenvolvimento, regras de negócio e critérios de aceite |
| `openspec/specs/` | Especificações em vigor: `catalogo-local` e `dados-autopecas` |
| `openspec/changes/archive/2026-12-16-cadastro-consulta-etb/` | Mudança arquivada: proposta, decisões, cenários e tarefas de cadastro e consulta |
| `openspec/changes/archive/2026-12-16-fichas-autopecas/` | Mudança arquivada: códigos relacionados, aplicações, medidas e fontes |
| `db/ETB-modelo.sql`, `db/002-autopecas.sql` e `db/003-ficha-manual.sql` | Esquema inicial do SQLite, extensão de autopeças e ficha técnica manual |
| `tests/test_modelo.py` e `tests/test_autopecas.py` | 14 testes do banco em memória |
| `amostras/recortes.json` | Transcrição provisória de quatro exemplos, sem vínculo com a base real |
| `.agents/skills/` e `.claude/skills/` | Instruções do OpenSpec para os assistentes |

A skill `etb-importar-pdf` foi criada separadamente. O pacote inicial do projeto não contém a aplicação Flask pronta nem uma cópia dessa skill. As imagens de referência mais recentes são `01-consulta.png` e `02-cadastro.png`, do pacote `ETB-cadastro-consulta.zip`.

> **Atenção ao histórico do projeto.** A especificação inicial mencionava revisão pela interface. A mudança `fichas-autopecas`, já arquivada, seguiu a decisão acima: a ficha mostra só dados conferidos e a quantidade de pendências. Manter a rastreabilidade e a conferência dos dados pelo assistente.

## 2. Estrutura proposta

A árvore mostra o destino planejado. Os nomes dentro de cada pasta indicam os principais arquivos. Criar os módulos à medida que cada funcionalidade for implementada.

```text
ETB-Codex/
├── backend/
│   ├── __init__.py
│   ├── app.py                       # create_app e registro das rotas
│   ├── config.py                    # Caminhos e configurações locais
│   ├── controllers/
│   │   ├── produto_controller.py
│   │   ├── fornecedor_controller.py
│   │   ├── categoria_controller.py
│   │   └── aplicacao_controller.py
│   ├── services/
│   │   ├── produto_service.py
│   │   ├── fornecedor_service.py
│   │   ├── categoria_service.py
│   │   ├── pesquisa_service.py
│   │   └── imagem_service.py
│   ├── repositories/
│   │   ├── produto_repository.py
│   │   ├── fornecedor_repository.py
│   │   ├── referencia_repository.py
│   │   ├── categoria_repository.py
│   │   └── aplicacao_repository.py
│   ├── models/
│   │   ├── produto.py
│   │   ├── fornecedor.py
│   │   ├── categoria.py
│   │   ├── referencia.py
│   │   ├── aplicacao.py
│   │   ├── caracteristica.py
│   │   └── imagem.py
│   ├── schemas/
│   │   ├── produto_schema.py
│   │   └── fornecedor_schema.py
│   ├── database/
│   │   ├── connection.py            # Conexão SQLite por requisição
│   │   └── migracoes.py             # Aplica os scripts de db/
│   ├── exceptions/
│   │   └── business_exception.py
│   └── utils/
│       ├── normalizador.py
│       └── formatador.py
├── frontend/
│   ├── templates/
│   │   ├── layouts/
│   │   │   └── base.html
│   │   ├── components/
│   │   │   ├── sidebar.html
│   │   │   ├── header.html
│   │   │   ├── produto_card.html
│   │   │   ├── paginacao.html
│   │   │   ├── filtros.html
│   │   │   └── modal_confirmacao.html
│   │   ├── catalogo/
│   │   │   ├── consulta.html
│   │   │   └── detalhes.html
│   │   ├── produto/
│   │   │   ├── cadastro.html
│   │   │   ├── dados_gerais.html
│   │   │   ├── referencias.html
│   │   │   ├── aplicacoes.html
│   │   │   └── imagens.html
│   │   ├── fornecedor/
│   │   │   ├── consulta.html
│   │   │   └── cadastro.html
│   │   └── categoria/
│   │       ├── consulta.html
│   │       └── cadastro.html
│   └── static/
│       ├── css/
│       │   ├── variables.css
│       │   ├── global.css
│       │   ├── layout.css
│       │   ├── components.css
│       │   ├── catalogo.css
│       │   └── cadastro.css
│       ├── js/
│       │   ├── api.js
│       │   ├── catalogo.js
│       │   ├── cadastro.js
│       │   ├── filtros.js
│       │   └── utils.js
│       ├── images/                  # Logotipo e imagens da interface
│       ├── fonts/
│       └── vendor/
│           ├── bootstrap/
│           └── bootstrap-icons/
├── db/                              # SQL versionado da aplicação
│   ├── ETB-modelo.sql
│   ├── 002-autopecas.sql
│   └── 003-ficha-manual.sql
├── instance/                        # Dados locais fora do controle de versão
│   ├── catalogo-etb.db
│   ├── produtos/                     # Fotos e desenhos cadastrados
│   ├── originais/                    # PDFs recuperados do banco
│   ├── backups/
│   └── logs/
├── tests/
│   ├── test_modelo.py
│   ├── test_autopecas.py
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── fixtures/
├── amostras/
│   └── recortes.json
├── openspec/
│   ├── config.yaml
│   ├── specs/
│   └── changes/
│       ├── cadastro-consulta-etb/
│       └── fichas-autopecas/
├── .agents/skills/
├── .claude/skills/
├── docs/
│   ├── estrutura do projeto.md
│   ├── banco-dados.md
│   ├── tecnologias.md
│   ├── design-system.md
│   └── prototipos/
│       ├── 01-consulta.png
│       └── 02-cadastro.png
├── AGENTS.md
├── CLAUDE.md
├── README.md
├── ESPECIFICACAO.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .gitignore
├── run.py
├── iniciar.bat
└── iniciar.sh
```

Os scripts SQL permanecem em `db/` porque os testes existentes leem esse diretório. O módulo `backend/database/migracoes.py` deverá aplicar os scripts uma única vez e registrar as versões. Evitar manter duas cópias de cada migração dentro da aplicação.

## 3. Back-end

| Camada | Responsabilidade | Exemplo na ETB |
|---|---|---|
| Controllers | Receber requisições e devolver HTML ou JSON | Receber um cadastro e mostrar o motivo de um conflito |
| Schemas | Validar a entrada e estruturar a resposta | Exigir nome e código ETB e manter referências como texto |
| Services | Aplicar regras de negócio e controlar transações | Salvar a ficha e todos os vínculos juntos |
| Repositories | Executar consultas SQL parametrizadas | Consultar uma referência pelo fornecedor, código e variante |
| Models | Representar os dados do domínio | Produto, fornecedor, referência e aplicação |
| Database | Abrir conexões e manter a versão do esquema | Ativar chaves estrangeiras em cada conexão |

### Fluxo de cadastro

1. O formulário envia a ficha e as referências ao controller.
2. O schema valida os campos. O serviço abre uma transação e verifica os vínculos.
3. Os repositórios persistem os dados na mesma conexão.
4. Se uma referência pertencer a outro produto do mesmo fornecedor e variante, o serviço desfaz toda a operação. A tela identifica o conflito e preserva os valores digitados.
5. Quando o cadastro termina com sucesso, a tela recebe o identificador da ficha e permite abrir seus detalhes.

### Rotas propostas

As rotas de página renderizam os templates Jinja. A API atende buscas, filtros e alterações sem recarregar a tela inteira.

| Método | Caminho | Finalidade |
|---|---|---|
| GET | `/catalogo` | Abrir a consulta |
| GET | `/produtos/novo` | Abrir cadastro vazio |
| GET | `/produtos/{id}/editar` | Abrir cadastro preenchido |
| GET | `/api/produtos` | Pesquisar e paginar produtos |
| GET | `/api/produtos/{id}` | Consultar uma ficha |
| POST | `/api/produtos` | Criar produto e vínculos |
| PUT | `/api/produtos/{id}` | Atualizar a ficha |
| PATCH | `/api/produtos/{id}/status` | Ativar ou inativar |
| GET | `/api/produtos/{id}/referencias` | Listar referências comerciais |
| GET | `/api/produtos/{id}/aplicacoes` | Consultar aplicações |
| POST | `/api/produtos/{id}/imagens` | Adicionar foto ou desenho |
| GET, POST | `/api/fornecedores` | Listar ou cadastrar fornecedores |
| GET, POST | `/api/categorias` | Listar ou cadastrar categorias |

## 4. Front-end

### Consulta do catálogo

A busca aceita código ETB, referência comercial, código relacionado, nome ou aplicação. A consulta deve oferecer cartões e lista, filtros por categoria e fornecedor e uma única entrada por produto. Se o código coincidir com mais de uma peça, exibir todas e explicar cada correspondência.

**Exemplo de busca.** Após a conferência da fonte, procurar `0001108183` pode encontrar a peça `ZM 4-382` pelo motor de partida Bosch `0.001.108.183`. Procurar `2339305018` encontra a mesma ficha pela relação “substitui Bosch 2.339.305.018”. Esses dois motivos devem continuar distintos.

### Cadastro e edição

| Aba | Campos e ações |
|---|---|
| Dados gerais | Código ETB, nome, categoria, marca, unidade, descrição, foto principal e características técnicas |
| Referências | Fornecedor, código original, variante e códigos relacionados com o papel de cada um |
| Aplicações | Montadora, modelo e observações sobre versão ou ano, quando disponíveis |
| Fotos e desenhos | Adicionar imagens, escolher a principal e consultar desenhos técnicos |

As características variam por categoria. Um induzido pode exigir tensão, diâmetros, comprimento, dentes e lâminas. Nas bobinas, indicar a presença de porta-escovas quando conhecida. Manter um campo sem valor quando a informação for desconhecida.

### Padrão visual

Centralizar as cores em `frontend/static/css/variables.css`. Usar menu lateral branco, painéis arredondados e tipografia Inter ou Poppins armazenada localmente. Configurar explicitamente os diretórios `frontend/templates/` e `frontend/static/` ao criar a aplicação Flask.

| Elemento | Cor sugerida |
|---|---|
| Ação principal e menu ativo | `#2D36EF` |
| Títulos | `#202653` |
| Fundo da página | `#F5F7FA` |
| Cartões | `#FFFFFF` |
| Destaques de categoria | `#00B8AF` e `#8B5CF6` |

## 5. Banco de dados e importação

| Estrutura | Função |
|---|---|
| `produto_etb`, `fornecedor`, `referencia` | Ficha própria da ETB e referências comerciais confirmadas |
| `documento`, `ocorrencia` | Edição do catálogo, página, posição, texto e situação da ficha |
| `codigo_fonte`, `atributo_fonte` | Códigos relacionados e valores técnicos conforme publicados |
| `aplicacao_fonte`, `midia_fonte` | Aplicações e mídias vinculadas à origem |
| `catalogo`, `origem_vinculada`, `busca_codigos` | Visões de produtos ativos e dados conferidos |
| `etb_pdf`, `etb_leitura`, `etb_pendencias` | PDF original, manifesto da importação e visão de pendências criados pela skill |

O esquema inicial guarda categoria como texto. Para manter categorias em cadastro próprio, planejar uma migração que preserve os valores existentes. Também será preciso definir o armazenamento de características e imagens manuais sem exigir um PDF fictício.

### Regras de integridade

- Manter o código ETB único. Preservar pontuação, letras e zeros iniciais dos códigos de origem.
- Identificar a referência comercial pela combinação de fornecedor, código e variante. Usar a chave normalizada somente para pesquisa.
- Não unir peças por semelhança de nome, fotografia ou medida. Conservar a origem de informações divergentes.
- Separar a confirmação do vínculo da revisão de cada atributo. Não publicar automaticamente uma informação ainda pendente.

### Fluxo exclusivo do Claude e do Codex

1. Identificar o PDF, o fornecedor e o mesmo arquivo SQLite configurado para a aplicação. Se houver mais de uma base plausível, confirmar o destino antes de escrever.
2. Usar a skill `etb-importar-pdf` no ambiente em que estiver disponível. Ela inclui `SKILL.md`, `references/formato.md`, `scripts/etb.py` e os scripts SQL compatíveis.
3. Separar as fichas, validar o manifesto e verificar duplicação por fornecedor e SHA-256. Fazer backup antes de alterar uma base existente.
4. Gravar uma transação por documento, com dados pendentes e página de origem. O assistente informa itens incluídos, duplicidades e dúvidas.
5. Conferir os vínculos com a equipe pelo assistente. A skill de importação deixa as fichas pendentes. A aprovação definitiva exige um procedimento separado antes da publicação no catálogo ativo.

O acesso direto à base exige que o assistente esteja no ambiente do projeto. Em uma sessão remota com uma cópia do banco, a atualização dessa cópia não altera o computador local.

## 6. Tecnologias e execução

| Uso | Escolha proposta |
|---|---|
| Aplicação | Python 3.12+, Flask, Jinja2 e Waitress |
| Persistência | SQLite e módulo `sqlite3` do Python |
| Interface | HTML, CSS, Bootstrap 5, Bootstrap Icons, JavaScript e Fetch API |
| Validação e imagens | Pydantic e Pillow, conforme as tarefas de implementação |
| Leitura dos PDFs pelo assistente | PyMuPDF e leitura visual das páginas |
| Testes | `unittest` no pacote inicial, pytest e Playwright previstos para etapas posteriores |
| Qualidade | Ruff e mypy propostos para análise do código |
| Especificações | OpenSpec, com Superpowers opcional para desenvolvimento orientado a testes |
| Distribuição futura | PyInstaller, se for necessário distribuir um executável |

Os inicializadores planejados são `iniciar.bat` no Windows e `./iniciar.sh` no Linux. Eles deverão verificar o ambiente, preparar o banco sem apagar dados, iniciar o servidor em `127.0.0.1` e abrir o navegador. Node.js, quando usado para instalar o OpenSpec pelo npm, é uma ferramenta de desenvolvimento.

## 7. Próximas tarefas

1. **Operação local.** Começar pelas tarefas 1.2 e 1.3 de `cadastro-consulta-etb`. Testar abertura sem internet e persistência após reinício. Implementar o Flask e a inicialização da base.
2. **Cadastro.** Cobrir a criação e a edição de fichas, as referências duplicadas e a reversão de gravações incompletas.
3. **Consulta.** Implementar cartões, lista, filtros e busca por códigos com zeros iniciais.
4. **Fichas técnicas.** Ajustar a mudança `fichas-autopecas` ao fluxo de conferência pelo assistente. Testar migrações, motivos da busca e atributos por categoria.
5. **Aceite.** Verificar as telas sem internet, testar restauração em outra pasta e executar a suíte completa. Atualizar os arquivos `tasks.md` conforme os resultados.

### Verificação disponível no pacote inicial

Executar a partir da raiz do projeto, com Python e a CLI do OpenSpec disponíveis.

```sh
python -m unittest discover -s tests -v
openspec validate --all --strict --no-interactive
openspec status --change cadastro-consulta-etb
openspec status --change fichas-autopecas
```

O comando de status verifica os documentos do planejamento. O andamento da implementação está nas caixas de seleção de cada `tasks.md`.
