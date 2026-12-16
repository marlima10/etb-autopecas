# Design

## Context

Há um modelo inicial de dados e quatro recortes preliminares. Os PDFs completos serão enviados depois. A primeira versão deve funcionar em um computador sem internet após a instalação.

## Goals / Non-Goals

- Entregar cadastro, alteração e busca manual com referências rastreáveis.
- Adiar leitura automática, publicação para clientes e acesso simultâneo por rede. Não presumir que itens com textos semelhantes são equivalentes.

## Decisions

1. Flask serve páginas HTML com Jinja, Bootstrap e JavaScript locais em 127.0.0.1. Manter validação nas rotas, regras de vínculo em funções de serviço e acesso SQLite separado. Isso permite testar as regras isoladamente.
2. Usar sqlite3 com parâmetros vinculados e chaves estrangeiras ativas por conexão. Abrir uma transação por salvamento. Em conflito, reverter toda a transação e explicar qual referência precisa de revisão.
3. Armazenar códigos como texto sem espaços externos. Manter zeros, caixa e pontuação. Usar variante vazia se ausente. A busca textual por nome aceita trechos. Combinar código de origem e fornecedor na mesma referência ao aplicar os dois filtros.
4. Usar a visão catalogo e EXISTS para evitar duplicação das fichas. Tratar vínculos inativos separadamente. Conservar as tabelas de documentos e ocorrências para a futura importação.
5. Manter o arquivo de dados fora do diretório público. Usar um banco temporário independente por teste. Carregar o esquema inicial apenas em banco novo.

## Risks / Trade-offs

- Um PDF pode apresentar o mesmo código para várias embalagens. Confirmar com amostras antes de definir a chave final.
- As tabelas de documentos antecipam um fluxo futuro. Qualquer mudança em dados já persistidos exigirá uma migração ensaiada em cópia.
- Se for necessário acesso por rede, revisar a arquitetura de implantação e a autenticação.

## Open Questions

- Como a ETB numera fichas e classifica variantes?
- Quais atributos devem coincidir para confirmar equivalência entre fornecedores?
