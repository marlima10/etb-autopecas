# Design

## Context

Quatro recortes permitem modelar os dados. Ainda faltam documentos completos, identificação dos fornecedores, edição e página de origem.

## Goals / Non-Goals

A mudança cobre estrutura, conferência e pesquisa de evidências. A importação automática e o catálogo público serão tratados separadamente.

## Decisions

1. Relacionar cada fato à ocorrência do documento. Manter no texto original anotações sem código, como uma marca após “Substitui”. Mostrar ao revisor o recorte com texto, imagem e desenho disponíveis.
2. Manter campos revisados separados dos pendentes. A visão origem_vinculada restringe as origens válidas. Para cada tabela técnica filtrar também revisado=1. A visão busca_codigos já inclui ambas as verificações.
3. Pesquisar a chave sem pontos, espaços e hífens em maiúsculas, mantendo zeros e o código bruto. Reunir os motivos por produto, sem fundir cadastros. Aplicar filtros de fornecedor à mesma origem que produziu o resultado.
4. Usar números para filtros técnicos apenas quando valor e unidade forem conhecidos ou o atributo for uma contagem. Preservar o valor impresso. Distinguir dentes de dentes/estrias.
5. Simular os exemplos apenas em testes. Os quatro objetos JSON não devem ser semeados como produtos de produção. Para revisão de ponta a ponta, usar documentos sintéticos identificados como testes ou os PDFs fornecidos posteriormente.

## Risks / Trade-offs

Informações divergentes continuam visíveis por fonte, sem substituir o valor ETB. A identificação de equivalências precisa de critérios por categoria. A migração 002 exige uma base com o esquema inicial e deve ser executada uma única vez. Para bases existentes, ensaiar primeiro em cópia.

## Ficha manual e armazenamento
O formulário mantém atributos, aplicações e mídias da ETB em tabelas próprias por produto. As imagens manuais ficam no diretório produtos ao lado do banco. A ficha consulta evidências documentais em modo de leitura. A conferência pelo assistente ocorre fora da interface web, conforme a estrutura do projeto.

As características manuais aceitam apenas as unidades previstas para cada campo: V para tensão e mm para medidas. Sem unidade, o valor fica com unidade pendente e sem número para filtros. Lâminas, dentes e dentes/estrias são contagens inteiras. Montadora e modelo só são preenchidos quando a associação foi confirmada; o restante fica no trecho da aplicação. As imagens são validadas pelo conteúdo (PNG, JPEG, WEBP ou GIF) e gravadas em produtos/<id da peça>/ com nome gerado. Se a transação for desfeita, os arquivos novos são apagados. Arquivos de mídias removidas são apagados só após a confirmação. Um formulário sem a seção técnica preserva os dados técnicos existentes.

Na ficha, cada característica das fontes é divergente quando o valor difere do cadastro ETB, comparando vírgula e ponto como separador decimal, ou quando as duas unidades são conhecidas e diferentes. Unidade pendente no cadastro não gera divergência. A ficha não oferece conferência: mostra apenas a quantidade de itens pendentes das ocorrências vinculadas.

A consulta compara números somente pelo valor_numerico registrado. Um valor lido sem esse número, mesmo com unidade, não entra nos filtros numéricos: a conversão é decisão da conferência, não da busca. A busca por aplicação compara trechos sem diferenciar maiúsculas; os filtros de montadora e modelo exigem a associação confirmada no mesmo registro.

