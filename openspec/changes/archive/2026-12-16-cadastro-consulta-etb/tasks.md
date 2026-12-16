# Tasks

## 1. Modelo e operação local

- [x] 1.1 Registrar o modelo inicial SQLite e verificar as restrições de identidade com dados fictícios.
- [x] 1.2 Escrever um teste de abertura offline e persistência após reinício e conferir a falha esperada.
- [x] 1.3 Criar a aplicação Flask, a inicialização de base nova e os recursos locais. Reexecutar o teste.

## 2. Cadastro

- [x] 2.1 Escrever testes de integração para criar e editar fichas e fornecedores, rejeitar duplicação e desfazer uma gravação parcial. Conferir as falhas esperadas.
- [x] 2.2 Implementar o cadastro transacional e mensagens de conflito. Executar os testes e refatorar com a suíte passando.

## 3. Consulta

- [x] 3.1 Criar testes para busca por referência, ambiguidade, zeros iniciais, filtros combinados e resultado vazio. Verificar as falhas.
- [x] 3.2 Implementar a busca e a tela de detalhes com referências ativas. Executar os testes e revisar o código.

## 4. Aceite

- [x] 4.1 Conferir os cenários no navegador sem internet, incluindo edição e reinício.
- [x] 4.2 Executar a suíte completa e validar a mudança com OpenSpec em modo estrito. Registrar resultados antes de arquivar.

## Evidências de verificação

- Antes da implementação, os 14 testes do modelo passaram. Os novos testes de integração falharam na abertura da aplicação Flask, e o primeiro aceite no Chromium falhou ao tentar preencher o cadastro de fornecedor.
- `python -m unittest discover -s tests -v` e `python -m pytest -q` passaram nos mesmos 20 testes com bases descartáveis. A suíte cobre conflito na segunda referência, reversão da transação, preservação de zeros e reativação do vínculo original.
- `python -m tests.e2e.navegador` passou no Chromium em Linux, com requisições externas bloqueadas. O aceite cobre cadastro, edição, conflitos, variantes, filtros combinados, cartões, lista, largura de celular e reabertura do mesmo banco após trocar o processo servidor.
- `python -m ruff check .` passou. `openspec validate --all --strict --no-interactive` validou as duas mudanças.
