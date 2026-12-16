# ETB | Catálogo local de autopeças

Aplicação local para cadastrar peças e fornecedores, vincular referências comerciais e consultar as fichas por código ou nome. O catálogo começa vazio. Após a instalação, as telas funcionam sem internet.

## 1. Tecnologias do projeto

| Tecnologia | Finalidade |
| --- | --- |
| Python | Linguagem principal |
| Flask | Backend |
| SQLite | Banco de dados local |
| Bootstrap 5 | Interface responsiva |
| JavaScript | Interatividade |
| PyMuPDF | Extração dos catálogos |
| Pytest | Testes automatizados |
| Ruff | Análise e formatação de código |
| OpenSpec | Especificação e planejamento |
| Superpowers | Boas práticas de desenvolvimento |

O uso de PyMuPDF está previsto para a etapa de importação de PDFs. A suíte de integração usa `unittest` e também pode ser executada com Pytest. O Ruff verifica o código Python.

## Referências visuais das telas

As imagens orientam a disposição dos elementos na interface. Os dados exibidos são ilustrativos. As funcionalidades de cada etapa seguem as mudanças do OpenSpec.

### Catálogo de peças

![Catálogo com busca por código, filtros, seleção de categoria e cartões de peças com acesso aos detalhes.](docs/telas/catalogo.png)

### Cadastro de peça

![Cadastro com foto principal ao lado dos campos de identificação, características técnicas abaixo e abas para referências, aplicações e imagens.](docs/telas/cadastro.png)

## Executar o catálogo

Na raiz do projeto, use Python 3.12 ou superior e SQLite 3.31 ou superior. A instalação inicial das dependências requer internet ou pacotes disponíveis localmente. O passo a passo completo para Windows e Ubuntu, com instalação do Python, cópia de segurança, atualização e solução de problemas, está em [INSTALACAO.md](INSTALACAO.md).

**Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./iniciar.sh
```

**Windows**

```bat
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
iniciar.bat
```

O inicializador abre o catálogo em `http://127.0.0.1:5000`. Para encerrar, pressione Ctrl+C no terminal. Nas próximas sessões, basta executar o inicializador da sua plataforma. O banco permanece em `instance/catalogo-etb.db` e as fotos e desenhos da ficha ficam em `instance/produtos/`, ao lado do banco. A variável `ETB_BANCO` permite indicar outro caminho. Ao abrir uma base anterior, o catálogo aplica uma única vez as migrações pendentes de `db/` e registra cada versão; faça uma cópia do banco antes de atualizar.

Em **Fornecedores**, cadastre as empresas que publicam as referências. Em **Nova peça**, informe o código ETB, o nome e as referências que deseja vincular. No **Catálogo**, busque pelo código completo ou por parte do nome e combine os filtros de fornecedor e categoria.

## Arquivos principais

- [Estrutura do projeto](estrutura%20do%20projeto.md) descreve a organização atual do repositório e a arquitetura proposta para a aplicação Flask.
- [ESPECIFICACAO.md](ESPECIFICACAO.md) reúne regras, dados dos quatro recortes, telas e critérios de aceite.
- [AGENTS.md](AGENTS.md) orienta o Codex sobre arquitetura, testes e dados.
- [IMPORTAR_PDF.md](IMPORTAR_PDF.md) orienta o Codex sobre importar dados de PDF.
- As especificações em vigor ficam em [openspec/specs/](openspec/specs/): [catalogo-local](openspec/specs/catalogo-local/spec.md) e [dados-autopecas](openspec/specs/dados-autopecas/spec.md).
- [Cadastro e consulta](openspec/changes/archive/2026-12-16-cadastro-consulta-etb/tasks.md) foi a primeira entrega e [Fichas de autopeças](openspec/changes/archive/2026-12-16-fichas-autopecas/tasks.md), a segunda. As duas estão arquivadas com proposal.md, design.md, tasks.md, specs e as evidências de verificação. Novas mudanças ficam em `openspec/changes/`.
- [Amostras](amostras/recortes.json) contém transcrições preliminares. Os PDFs, os recortes originais e os cadastros reais ficam fora deste pacote.

## Verificar a base

Ative o ambiente virtual com `source .venv/bin/activate` no Linux ou `.venv\Scripts\activate.bat` no Prompt de Comando do Windows. Instale as dependências de desenvolvimento e execute as verificações.

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m pytest -q
python -m ruff check .
openspec validate --all --strict --no-interactive
```

Para conferir o layout, execute `python -m tests.e2e.layout`, que navega pelo menu em quatro larguras e verifica que nada pisca, desloca ou rola na horizontal. As regras de layout estão em [docs/padrao-de-layout.md](docs/padrao-de-layout.md).

Para o aceite no navegador, instale o Chromium de teste com `python -m playwright install chromium` ou indique um Chrome local em `ETB_CHROMIUM`. Execute `python -m tests.e2e.navegador`. O teste bloqueia requisições externas e reinicia o servidor com o mesmo banco temporário. Ele percorre três roteiros: cadastro e consulta, ficha técnica com fotos, desenhos e evidências sintéticas, e os quatro recortes de `amostras/` gravados como origens conferidas apenas no banco temporário.

Os scripts em db são executados em ordem. ETB-modelo.sql cria o esquema inicial em banco vazio. 002-autopecas.sql e 003-ficha-manual.sql são migrações que a aplicação aplica uma única vez ao abrir e registra na tabela etb_migracao. Não é necessário criar banco manualmente para testar.

## OpenSpec

O projeto já foi inicializado com OpenSpec 2.4.1. As skills do projeto estão em .agents/skills para Codex e .claude/skills para Claude Code. A licença do OpenSpec acompanha o pacote. O Superpowers é opcional e não está instalado aqui.

Para instalar a CLI pelo npm, se faltar, use Node.js 22.20.0 ou superior e execute o primeiro comando. Os demais consultam o planejamento.

```sh
npm install -g @fission-ai/openspec@2.4.1
openspec validate --all --strict --no-interactive
openspec list
```

As mudanças cadastro-consulta-etb e fichas-autopecas foram concluídas e arquivadas em openspec/changes/archive. Seus cenários estão em openspec/specs. Novas mudanças ficam em openspec/changes. Referência no [repositório oficial do OpenSpec](https://github.com/Fission-AI/OpenSpec).
