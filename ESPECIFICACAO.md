# Catálogo ETB de autopeças

Proposta inicial para desenvolvimento local com Codex e OpenSpec. As quatro imagens são amostras de formatos diferentes. Uma imagem não identifica, por si só, uma empresa, uma edição ou uma página do PDF.

## 1. Objetivo e escopo

A equipe da ETB precisa encontrar uma peça pelo código que o cliente conhece, consultar as características e saber de qual catálogo saiu cada informação. Uma ficha da ETB pode reunir referências confirmadas de vários fornecedores. A solução deve aceitar novos fornecedores e novas edições dos arquivos sem limite fixo de três.

A primeira entrega permite trabalhar manualmente, offline, em um computador. A segunda acrescenta características de autopeças e consulta por relações. A leitura automática de PDFs vem depois da análise dos documentos completos.

## 2. O que os quatro recortes mostram

As transcrições abaixo são provisórias. Conferir os caracteres no original, especialmente zeros, letras, pontos e hífens.

| Código em destaque | Dados visíveis | Tratamento |
|---|---|---|
| ZM 4-382 | 12 V, CAP ZM 4-382.91, aplicações por montadora, motores de partida, substituições, fotos e desenho | Preservar os grupos separados. Um motor de partida relacionado não é código alternativo da própria peça. |
| MCM013PE-C | Bobina de campo, 12 V, Bosch 6033AD1258, Ford F250, F350 e F4000 | Marcar o código Bosch como referência citada. Conferir sua função, o trecho “9,6” e a leitura de 0/O. |
| 4010 | Marca Bosch, original BB-2.004.014.975, 24 V, 337 mm, 10 dentes/estrias, 21 lâminas | Guardar o rótulo combinado. Separar diâmetro da massa de 74,9 mm e diâmetro do coletor de 45 mm. |
| 914004 | 12 V, três números originais, 29 lâminas, 9 dentes, coletor de 29 mm | Guardar um número por registro. “Substitui Mitsubishi” informa a marca sem código. Comprimento 106.5 e diâmetro 53.6 ficam sem unidade até conferência. |

## 3. Telas e fluxo

### Consulta

- Campo único de busca por código ETB, referência do fornecedor ou trecho do nome. A segunda etapa inclui códigos relacionados e aplicações.
- Filtros iniciais por fornecedor e categoria. Acrescentar tensão, montadora, modelo e dimensões confirmadas quando disponíveis.
- Uma linha por ficha ETB, com foto quando houver, código, nome, tensão quando conhecida, fornecedores e motivo de cada correspondência. Permitir abrir detalhes, editar, iniciar novo cadastro e limpar filtros.
- Mostrar todas as fichas em caso de ambiguidade. A busca por nome não depende de uma referência cadastrada.

### Cadastro e edição

1. Procurar a peça antes de criar uma ficha. A ETB informa código único e nome. Descrição, categoria e unidade de venda são opcionais.
2. Cadastrar ou escolher o fornecedor. Informar o código exatamente como publicado e a variante se houver. A marca citada pode ser diferente do fornecedor do catálogo.
3. Exibir referências já associadas e alertar em caso de conflito com outra ficha. Salvar o conjunto em uma única transação.
4. Na etapa de dados técnicos, organizar a ficha em dados ETB, fornecedores, códigos relacionados, aplicações, características e mídias. Exibir separadamente informações divergentes com suas fontes.

### Revisão de documentos

Uma fila mostra, lado a lado, o trecho de origem e a ficha candidata. O operador pode vincular, criar ficha, deixar pendente ou ignorar com motivo. Um vínculo confirmado ainda pode ter campos não conferidos. A consulta de informações técnicas usa somente campos revisados de origens vinculadas a referências e produtos ativos.

## 4. Identidade e busca

- Preservar códigos como texto, inclusive zeros iniciais. O código ETB é único. A chave de uma referência comercial é fornecedor, código e variante.
- Para procurar códigos, aceitar uma chave auxiliar em maiúsculas sem pontos, espaços ou hífens. Exibir sempre o original. Não remover zeros nem trocar letras por números.
- Identificar cada relação pelo rótulo da fonte. “Original”, “motor de partida”, “substitui”, “CAP” e “citado” são papéis separados. A relação “substitui” tem direção. Não inferir a relação inversa.
- Uma aplicação informa onde a peça é usada. Preservar o texto integral se o fabricante, o veículo, a versão ou o ano estiverem incertos. Não distribuir uma lista de modelos por todas as marcas automaticamente.
- Nome, foto, código semelhante ou mesmas medidas podem sugerir candidatos. A decisão de unir fichas exige conferência. Tensão divergente exige revisão antes de vincular.
- Distinguir tensão, comprimento, diâmetro, diâmetro da massa, diâmetro do coletor, lâminas, dentes e dentes/estrias. Não tratar ausência como zero. Não comparar números sem unidade com medidas em mm.

## 5. Exemplos de aceite

Os resultados de códigos relacionados pressupõem dados já conferidos em uma simulação.

| Pesquisa ou ação | Resultado esperado |
|---|---|
| 0001108183 | Encontrar a ficha ligada a ZM 4-382 pelo motor de partida Bosch 0.001.108.183. |
| 2339305018 | Mostrar a mesma ficha pelo motivo “substitui Bosch 2.339.305.018”. |
| MD619164 ou M106X57671 | Localizar a ficha ligada a 914004 pelo número original, uma vez por resultado. |
| Duas peças com o mesmo código normalizado | Mostrar os dois resultados e suas fontes, sem alterar vínculos. |
| Buscar 24 V no conjunto de exemplos | Mostrar 4010 quando a tensão estiver conferida. |
| Salvar uma ficha nova com uma referência já usada pelo mesmo fornecedor e variante | Explicar o conflito e desfazer toda a operação. |
| Reabrir o mesmo PDF renomeado, do mesmo fornecedor | Retomar a revisão da edição existente. |
| Receber edição com uma medida divergente | Preservar a anterior, indicar divergência e pedir revisão. |

## 6. Arquitetura e banco

Python e Flask em 127.0.0.1, páginas Jinja, Bootstrap local, CSS e JavaScript. SQLite com chaves estrangeiras ativadas a cada conexão. A aplicação deve abrir sem internet após a instalação. Guardar banco e documentos fora da pasta pública.

| Entidades | Função |
|---|---|
| produto_etb, fornecedor, referencia | Cadastro próprio, empresa de origem e referências confirmadas. |
| documento, ocorrencia | Arquivo identificado por fornecedor e SHA-256, página, posição, texto e decisão de revisão. |
| codigo_fonte | Um código relacionado por linha, com papel, marca quando conhecida e chave auxiliar de busca. |
| atributo_fonte | Campo, valor lido, número interpretado opcional, unidade e revisão. |
| aplicacao_fonte, midia_fonte | Aplicação original, dados conferidos, fotos, desenhos e recortes locais. |

As extensões de origem descrevem evidências dos documentos. Se a equipe quiser editar atributos técnicos sem documento, prever uma origem manual explícita antes de liberar esse fluxo. Não fabricar arquivos ou páginas para preencher a base.

## 7. Ordem de trabalho no Codex

1. Aplicar a mudança cadastro-consulta-etb. Começar com abertura offline, persistência e cadastro. Validar a consulta antes de prosseguir.
2. Aplicar fichas-autopecas. Integrar o modelo técnico à interface e aos filtros. Verificar a apresentação dos motivos da busca.
3. Com PDFs completos, avaliar texto, imagens e tabelas por formato. Criar uma mudança própria de importação com PyMuPDF e OCR apenas quando necessário. Verificar separação de múltiplas peças na mesma página, dados ausentes e rastreabilidade.
4. Planejar cópia e restauração do banco junto com os documentos, exportação CSV/JSON e eventual PDF da ETB.

## 8. Decisões pendentes

- Formato definitivo do código ETB e regra de numeração.
- Lista oficial de fornecedores e categorias, critérios de equivalência por família e interpretação de CAP.
- Campos que a ETB deseja manter manualmente sem origem documental.
- Eventual catálogo externo, informações visíveis e autorização para reutilizar imagens.
