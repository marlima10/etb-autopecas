-- Aplicar uma vez após 002-autopecas.sql, com SQLite 3.31 ou superior.
-- Dados cadastrados pela ETB, separados das evidências lidas nos documentos.
PRAGMA foreign_keys=ON;
BEGIN;

-- O valor fica como digitado. O número só serve a filtros quando a unidade é conhecida.
-- Unidade nula significa unidade pendente, nunca uma unidade presumida.
CREATE TABLE atributo_manual (
  id INTEGER PRIMARY KEY,
  produto_id INTEGER NOT NULL REFERENCES produto_etb(id),
  campo TEXT NOT NULL CHECK(campo=trim(campo) AND length(campo)>0),
  valor TEXT NOT NULL CHECK(length(trim(valor))>0),
  valor_numerico REAL CHECK(typeof(valor_numerico) IN ('null','real','integer')),
  unidade TEXT CHECK(unidade IS NULL OR length(trim(unidade))>0),
  UNIQUE(produto_id,campo)
);

-- Montadora e modelo só são preenchidos quando a associação foi confirmada.
CREATE TABLE aplicacao_manual (
  id INTEGER PRIMARY KEY,
  produto_id INTEGER NOT NULL REFERENCES produto_etb(id),
  montadora TEXT,
  modelo TEXT,
  texto TEXT,
  CHECK(length(trim(coalesce(montadora,'')||coalesce(modelo,'')||coalesce(texto,'')))>0)
);
CREATE INDEX ix_aplicacao_manual_produto ON aplicacao_manual(produto_id);
CREATE INDEX ix_aplicacao_manual_veiculo ON aplicacao_manual(montadora,modelo);

-- O caminho é relativo ao diretório produtos ao lado do banco.
CREATE TABLE midia_manual (
  id INTEGER PRIMARY KEY,
  produto_id INTEGER NOT NULL REFERENCES produto_etb(id),
  tipo TEXT NOT NULL CHECK(tipo IN ('foto','desenho_tecnico')),
  caminho_relativo TEXT NOT NULL UNIQUE CHECK(length(trim(caminho_relativo))>0),
  principal INTEGER NOT NULL DEFAULT 0 CHECK(principal IN (0,1)),
  CHECK(principal=0 OR tipo='foto')
);
CREATE INDEX ix_midia_manual_produto ON midia_manual(produto_id);
CREATE UNIQUE INDEX ux_midia_principal ON midia_manual(produto_id) WHERE principal=1;

COMMIT;
