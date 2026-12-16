# Proposal

## Why

Um catálogo de autopeças mistura referências da peça com códigos de conjuntos, números originais, substituições e aplicações. A equipe precisa saber por que cada resultado apareceu.

## What Changes

- Registrar evidências por ocorrência e separar marca de fornecedor.
- Revisar códigos, atributos, aplicações e mídias individualmente.
- Explicar a origem de cada resultado e distinguir itens parecidos.

## Capabilities

### New Capabilities

- `dados-autopecas`: revisão e consulta de dados técnicos de fornecedores na ficha ETB.

### Modified Capabilities

## Impact

Depende do cadastro local planejado em cadastro-consulta-etb. Acrescenta a extensão SQLite 002-autopecas.sql ao esquema inicial. O processamento automático dos PDFs e a publicação externa ficam fora desta mudança.
