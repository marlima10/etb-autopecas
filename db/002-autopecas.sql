-- Aplicar uma vez após ETB-modelo.sql, com SQLite 3.31 ou superior.
-- Dados por ocorrência mantêm a edição de origem. Revisão individual por padrão.
PRAGMA foreign_keys=ON;
BEGIN;

CREATE TABLE codigo_fonte (
  id INTEGER PRIMARY KEY,
  ocorrencia_id INTEGER NOT NULL REFERENCES ocorrencia(id),
  tipo TEXT NOT NULL CHECK(tipo IN ('original','motor_partida','substitui','cap','citada')),
  marca TEXT,
  codigo TEXT NOT NULL CHECK(length(trim(codigo))>0),
  chave TEXT GENERATED ALWAYS AS
    (upper(replace(replace(replace(codigo,'.',''),'-',''),' ',''))) STORED
    CHECK(length(chave)>0),
  revisado INTEGER NOT NULL DEFAULT 0 CHECK(revisado IN (0,1))
);
CREATE INDEX ix_codigo_busca ON codigo_fonte(chave);
CREATE UNIQUE INDEX ux_codigo_fonte ON codigo_fonte(ocorrencia_id,tipo,coalesce(marca,''),codigo);

CREATE TABLE atributo_fonte (
  id INTEGER PRIMARY KEY,
  ocorrencia_id INTEGER NOT NULL REFERENCES ocorrencia(id),
  campo TEXT NOT NULL CHECK(length(trim(campo))>0),
  valor_lido TEXT NOT NULL CHECK(length(trim(valor_lido))>0),
  valor_numerico REAL CHECK(typeof(valor_numerico) IN ('null','real','integer')),
  unidade TEXT,
  revisado INTEGER NOT NULL DEFAULT 0 CHECK(revisado IN (0,1)),
  UNIQUE(ocorrencia_id,campo,valor_lido,unidade)
);
CREATE TABLE aplicacao_fonte (
  id INTEGER PRIMARY KEY,
  ocorrencia_id INTEGER NOT NULL REFERENCES ocorrencia(id),
  texto TEXT NOT NULL CHECK(length(trim(texto))>0),
  montadora TEXT,
  modelo TEXT,
  revisado INTEGER NOT NULL DEFAULT 0 CHECK(revisado IN (0,1))
);
CREATE INDEX ix_aplicacao_fonte ON aplicacao_fonte(ocorrencia_id);
CREATE INDEX ix_aplicacao_veiculo ON aplicacao_fonte(montadora,modelo);

CREATE TABLE midia_fonte (
  id INTEGER PRIMARY KEY,
  ocorrencia_id INTEGER NOT NULL REFERENCES ocorrencia(id),
  tipo TEXT NOT NULL CHECK(tipo IN ('foto','desenho_tecnico','recorte')),
  caminho_relativo TEXT NOT NULL CHECK(length(trim(caminho_relativo))>0),
  revisado INTEGER NOT NULL DEFAULT 0 CHECK(revisado IN (0,1)),
  UNIQUE(ocorrencia_id,caminho_relativo)
);

-- O vínculo da ficha e a revisão do campo são independentes.
CREATE VIEW origem_vinculada AS
SELECT p.id AS produto_id, p.codigo_etb, r.fornecedor_id, r.id AS referencia_id,
       o.id AS ocorrencia_id, o.documento_id, o.pagina, o.posicao
FROM ocorrencia o JOIN referencia r ON r.id=o.referencia_id
JOIN produto_etb p ON p.id=r.produto_id
WHERE o.situacao='vinculada' AND p.ativo=1 AND r.ativo=1;

-- Complemento à busca principal por produto e referência direta.
-- A chave de busca nunca autoriza unir registros nem prova intercambialidade.
CREATE VIEW busca_codigos AS
SELECT v.*, c.tipo, c.marca, c.codigo, c.chave
FROM origem_vinculada v JOIN codigo_fonte c USING(ocorrencia_id)
WHERE c.revisado=1;

-- Exemplo de parâmetro :busca = '2.339.305.018' ou '2339305018'.
-- SELECT * FROM busca_codigos
-- WHERE chave=upper(replace(replace(replace(:busca,'.',''),'-',''),' ',''));
-- Para a lista final, agrupar por produto_id e preservar cada motivo e fonte.
COMMIT;
