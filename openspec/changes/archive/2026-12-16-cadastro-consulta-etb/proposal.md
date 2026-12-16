# Proposal

## Why

Uma referência como 00127 só tem significado no contexto do fornecedor. A equipe da ETB precisa localizar o produto mesmo quando o fornecedor usa outro código e distinguir códigos coincidentes que representam produtos diferentes.

## What Changes

- Cadastrar fornecedores e fichas ETB locais, com nome, código interno, descrição, unidade e categoria.
- Associar referências conferidas à ficha e rejeitar conflitos sem salvar alterações parciais.
- Consultar por nome ou código e filtrar por fornecedor e categoria. Abrir a ficha com todas as referências ativas.

A primeira entrega cobre o trabalho manual. Importação dos PDFs dos fornecedores, tratamento de imagens, exportação e geração de um catálogo para clientes ficam para mudanças próprias.

## Capabilities

### New Capabilities

- `catalogo-local`: manutenção e consulta offline das fichas ETB e das referências dos fornecedores.

### Modified Capabilities

## Impact

O modelo inicial está em db/ETB-modelo.sql. A implementação futura usará Flask, SQLite e recursos de interface locais. A proposta pressupõe uma estação de trabalho. A estrutura das variantes e a convenção definitiva do código ETB dependem de amostras reais.
