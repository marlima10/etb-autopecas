-- Catálogo ETB | Proposta de modelo SQLite para uma base nova e vazia
-- Uso opcional: sqlite3 catalogo-etb.db < ETB-modelo.sql
-- Em cada conexão da aplicação, antes de iniciar transações:
PRAGMA foreign_keys = ON;

BEGIN;

CREATE TABLE fornecedor (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0)
);

CREATE TABLE produto_etb (
    id INTEGER PRIMARY KEY,
    codigo_etb TEXT NOT NULL UNIQUE
        CHECK (codigo_etb = trim(codigo_etb) AND length(codigo_etb) > 0),
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0),
    categoria TEXT,
    descricao TEXT,
    unidade TEXT,
    ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
);

-- Uma linha por referência conferida. O identificador é textual.
-- A variante só é preenchida quando o mesmo código abrange opções distintas.
CREATE TABLE referencia (
    id INTEGER PRIMARY KEY,
    fornecedor_id INTEGER NOT NULL REFERENCES fornecedor(id),
    produto_id INTEGER NOT NULL REFERENCES produto_etb(id),
    codigo_original TEXT NOT NULL
        CHECK (codigo_original = trim(codigo_original) AND length(codigo_original) > 0),
    variante TEXT NOT NULL DEFAULT '' CHECK (variante = trim(variante)),
    descricao_original TEXT,
    ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1)),
    UNIQUE (fornecedor_id, codigo_original, variante),
    UNIQUE (fornecedor_id, id)
);

-- Cada edição recebida conserva seu próprio arquivo, sem sobrescrever a anterior.
-- Calcular o SHA-256 em hexadecimal minúsculo a partir dos bytes do PDF.
CREATE TABLE documento (
    id INTEGER PRIMARY KEY,
    fornecedor_id INTEGER NOT NULL REFERENCES fornecedor(id),
    caminho_relativo TEXT NOT NULL CHECK (length(trim(caminho_relativo)) > 0),
    sha256 TEXT NOT NULL CHECK (length(sha256) = 64 AND sha256 NOT GLOB '*[^0-9a-f]*'),
    importado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (fornecedor_id, sha256),
    UNIQUE (fornecedor_id, id)
);

-- Uma ocorrência é um trecho ou linha de uma página, antes de qualquer união.
-- A posição é estável na página. Preservar o texto mesmo após revisão.
-- As duas chaves compostas impedem cruzar fornecedores por engano.
CREATE TABLE ocorrencia (
    id INTEGER PRIMARY KEY,
    fornecedor_id INTEGER NOT NULL,
    documento_id INTEGER NOT NULL,
    pagina INTEGER NOT NULL CHECK (typeof(pagina) = 'integer' AND pagina >= 1),
    posicao INTEGER NOT NULL CHECK (typeof(posicao) = 'integer' AND posicao >= 1),
    texto_original TEXT NOT NULL CHECK (length(trim(texto_original)) > 0),
    codigo_lido TEXT,
    referencia_id INTEGER,
    situacao TEXT NOT NULL DEFAULT 'pendente'
        CHECK (situacao IN ('pendente', 'vinculada', 'ignorada')),
    observacao TEXT,
    FOREIGN KEY (fornecedor_id, documento_id) REFERENCES documento(fornecedor_id, id),
    FOREIGN KEY (fornecedor_id, referencia_id) REFERENCES referencia(fornecedor_id, id),
    UNIQUE (documento_id, pagina, posicao),
    CHECK ((situacao = 'vinculada') = (referencia_id IS NOT NULL)),
    CHECK (situacao <> 'ignorada' OR length(trim(coalesce(observacao, ''))) > 0)
);

CREATE INDEX ix_referencia_produto ON referencia(produto_id);
CREATE INDEX ix_referencia_codigo ON referencia(codigo_original);
CREATE INDEX ix_ocorrencia_referencia ON ocorrencia(fornecedor_id, referencia_id);
CREATE INDEX ix_ocorrencia_documento ON ocorrencia(fornecedor_id, documento_id);
CREATE INDEX ix_ocorrencia_pendencia ON ocorrencia(situacao, documento_id, pagina);

-- Resumo sem multiplicar produtos por quantidade de referências ou páginas.
CREATE VIEW catalogo AS
SELECT p.id, p.codigo_etb, p.nome, p.categoria, p.descricao, p.unidade,
       (SELECT COUNT(DISTINCT r.fornecedor_id) FROM referencia r
        WHERE r.produto_id = p.id AND r.ativo = 1) AS fornecedores_ativos
FROM produto_etb p WHERE p.ativo = 1;

COMMIT;

-- Exemplo para a aplicação: vincular :codigo como texto, inclusive zeros à esquerda.
-- SELECT c.* FROM catalogo c
-- WHERE c.codigo_etb = :codigo OR EXISTS (
--     SELECT 1 FROM referencia r
--     WHERE r.produto_id = c.id AND r.codigo_original = :codigo AND r.ativo = 1
-- );
--
-- Para um código ambíguo, mostrar as opções e seus fornecedores.
-- Abrir as fontes de uma ficha:
-- SELECT f.nome, r.codigo_original, r.variante, d.caminho_relativo, o.pagina
-- FROM referencia r JOIN fornecedor f ON f.id = r.fornecedor_id
-- LEFT JOIN ocorrencia o ON o.referencia_id = r.id
-- LEFT JOIN documento d ON d.id = o.documento_id
-- WHERE r.produto_id = :produto_id AND r.ativo = 1
-- ORDER BY f.nome, r.codigo_original, d.importado_em DESC, o.pagina;
