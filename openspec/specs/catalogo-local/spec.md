# catalogo-local Specification

## Purpose
Manter e consultar, offline e em uma estação local, as fichas ETB e as referências de cada fornecedor. Uma referência só tem significado com o fornecedor e a variante, por isso a consulta localiza a ficha pelo código do fornecedor sem unir produtos diferentes que compartilham o mesmo código.

## Requirements

### Requirement: Manter fichas locais
O sistema SHALL permitir criar fornecedores, cadastrar e editar produtos com código ETB único e nome obrigatório, e manter os dados disponíveis offline após reinício.

#### Scenario: Reabrir a ficha editada
- **WHEN** a pessoa cadastra ETB-0001, edita a descrição e reabre a aplicação sem internet
- **THEN** a ficha exibe a descrição atualizada e permite edição

#### Scenario: Código interno repetido
- **WHEN** a pessoa tenta criar uma segunda ficha com um código ETB existente
- **THEN** o sistema informa o conflito e mantém a ficha original intacta

### Requirement: Preservar a identidade das referências
O sistema SHALL preservar códigos como texto, associar cada combinação de fornecedor, código e variante a um único produto e salvar a ficha com suas referências em uma única operação.

#### Scenario: Consultar por dois códigos
- **WHEN** a pessoa associa 00127 de A e B-904 de B a ETB-0001 e consulta cada código
- **THEN** cada busca encontra ETB-0001 uma única vez
- **AND** a ficha apresenta as duas referências, inclusive os zeros de 00127

#### Scenario: Conflito na segunda referência
- **WHEN** a pessoa salva uma nova ficha com uma referência livre e outra já associada ao mesmo fornecedor, código e variante em outra ficha
- **THEN** a aplicação identifica o conflito e não grava a nova ficha nem a referência livre
- **AND** o vínculo anterior permanece intacto

#### Scenario: Variantes distintas
- **WHEN** um fornecedor usa o mesmo código para duas variantes explicitamente diferentes
- **THEN** a pessoa consegue associar cada variante ao produto correspondente

### Requirement: Consultar sem unir produtos por semelhança
O sistema SHALL buscar fichas ativas por código exato ETB ou de referência ativa de fornecedor, ou parte do nome, e permitir combinar filtros de fornecedor e categoria.

#### Scenario: Mesmo código em fornecedores diferentes
- **WHEN** A e C usam 00127 para produtos distintos e a pessoa pesquisa 00127
- **THEN** a lista mostra as duas fichas com os fornecedores correspondentes
- **AND** ao filtrar por A a lista mantém apenas a ficha com a referência de A

#### Scenario: Busca por parte do nome e categoria
- **WHEN** a pessoa busca Modelo e seleciona a categoria Peças
- **THEN** cada ficha ativa de Peças cujo nome contém Modelo aparece uma única vez

#### Scenario: Nenhum resultado
- **WHEN** nenhuma ficha corresponde aos critérios
- **THEN** a consulta informa que não encontrou resultados e permite limpar os filtros

#### Scenario: Consultar em cartões ou lista
- **WHEN** a pessoa alterna a apresentação entre cartões e lista
- **THEN** a consulta mantém a busca e os filtros selecionados

#### Scenario: Identificar a correspondência
- **WHEN** a consulta encontra uma ficha por código ETB, nome ou referência
- **THEN** o resultado indica o motivo e permite abrir os detalhes com as referências ativas

#### Scenario: Editar o nome de um fornecedor
- **WHEN** a pessoa corrige o nome de um fornecedor cadastrado
- **THEN** suas referências passam a exibir o nome atualizado e preservam os códigos originais
