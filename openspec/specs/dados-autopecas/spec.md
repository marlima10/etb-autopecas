# dados-autopecas Specification

## Purpose
Registrar na ficha ETB os dados técnicos de autopeças, tanto os cadastrados pela ETB quanto os conferidos nos catálogos dos fornecedores, com códigos relacionados, características, aplicações e imagens. A consulta explica por que cada resultado apareceu e de qual documento e página veio cada informação, sem presumir unidades nem associações não confirmadas.

## Requirements

### Requirement: Explicar a relação que motivou a busca
A consulta SHALL indicar o código original da fonte, o papel da relação, o fornecedor e a página de cada correspondência revisada, agrupando o resultado por ficha ETB.

#### Scenario: Motor relacionado
- **WHEN** a pessoa procura 0001108183 com a origem ZM 4-382 conferida
- **THEN** a consulta identifica o motor de partida Bosch 0.001.108.183 como motivo

#### Scenario: Substituição informada na fonte
- **WHEN** a pessoa procura 2339305018 com a mesma origem conferida
- **THEN** a consulta informa que a peça substitui Bosch 2.339.305.018 segundo a fonte
- **AND** não cria substituição inversa nem altera o código da ficha

#### Scenario: Mesma chave de pesquisa
- **WHEN** duas fichas têm códigos relacionados que diferem apenas pela pontuação
- **THEN** as duas fichas aparecem separadamente com os códigos originais

### Requirement: Selecionar dados conferidos
A ficha SHALL preservar dados lidos e mostrar na consulta técnica somente campos revisados de ocorrências vinculadas a referências e produtos ativos.

#### Scenario: Referência citada sem função explícita
- **WHEN** o fornecedor cita Bosch 6033AD1258 sem informar o tipo de relação
- **THEN** o revisor pode classificá-la como citada sem afirmar que é original ou substituta

#### Scenario: Informação parcial
- **WHEN** a linha de substituição contém apenas Mitsubishi
- **THEN** a fonte conserva o texto e nenhuma referência numérica é criada

#### Scenario: Pendência em ficha vinculada
- **WHEN** uma referência está vinculada e um código relacionado aguarda conferência
- **THEN** esse código fica disponível para revisão e não participa da consulta técnica

### Requirement: Filtrar características e aplicações
O catálogo SHALL distinguir tipos de medida e preservar unidades desconhecidas e aplicações sem modelo confirmado.

#### Scenario: Filtro por tensão
- **WHEN** a equipe filtra por 24 V após conferir os quatro exemplos
- **THEN** a ficha de 4010 é exibida e as três indicações de 12 V ficam de fora

#### Scenario: Medida incompleta
- **WHEN** o comprimento lido para 914004 é 106.5 sem unidade explícita
- **THEN** a tela mostra que a unidade está pendente e não presume milímetros

#### Scenario: Aplicação parcial
- **WHEN** uma fonte cita várias marcas e um modelo sem mapear cada associação
- **THEN** a ficha conserva o trecho original sem criar combinações não confirmadas

### Requirement: Manter a ficha técnica manual
A aplicação SHALL salvar com a ficha os dados manuais da ETB, aplicações, fotos e desenhos. As evidências documentais conferidas serão apresentadas com sua origem e a conferência de pendências continuará no fluxo do assistente.

#### Scenario: Cadastrar fotos e desenhos
- **WHEN** a pessoa anexa duas fotos e um desenho, escolhe a foto principal e reabre a ficha
- **THEN** a galeria preserva os tipos e o cartão do catálogo mostra a foto principal

#### Scenario: Medidas manuais e aplicações
- **WHEN** a equipe informa características, unidade conhecida e aplicações no cadastro
- **THEN** a consulta e os detalhes exibem os dados como cadastro ETB e permitem sua edição
- **AND** as evidências de fornecedor mantêm valores, documento, página e posição próprios

#### Scenario: Atualizar base anterior
- **WHEN** a aplicação reabre uma base da primeira entrega ou uma base com a extensão documental já aplicada
- **THEN** as migrações pendentes são aplicadas uma vez e os dados existentes permanecem disponíveis
