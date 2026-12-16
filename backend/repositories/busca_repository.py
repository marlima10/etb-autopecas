"""Consultas do catálogo. Fontes documentais entram só quando conferidas e vinculadas."""

from sqlite3 import Row

from backend.database.connection import banco

# Restringe uma origem documental ao fornecedor filtrado (o mesmo que produziu o resultado).
_DO_FORNECEDOR = "(:fornecedor = '' OR v.fornecedor_id = :fornecedor)"

_FICHAS = f"""
WITH fontes AS (
    SELECT r.produto_id, r.codigo_original, r.fornecedor_id, f.nome
    FROM referencia r JOIN fornecedor f ON r.fornecedor_id = f.id WHERE r.ativo = 1
),
tecnicos AS (
    SELECT produto_id, campo, valor_numerico, unidade FROM atributo_manual
    UNION ALL
    SELECT v.produto_id, a.campo, a.valor_numerico, a.unidade
    FROM origem_vinculada v JOIN atributo_fonte a ON a.ocorrencia_id = v.ocorrencia_id
    WHERE a.revisado = 1 AND {_DO_FORNECEDOR}
),
veiculos AS (
    SELECT produto_id, montadora, modelo FROM aplicacao_manual
    UNION ALL
    SELECT v.produto_id, a.montadora, a.modelo
    FROM origem_vinculada v JOIN aplicacao_fonte a ON a.ocorrencia_id = v.ocorrencia_id
    WHERE a.revisado = 1 AND {_DO_FORNECEDOR}
)
SELECT c.*,
    (SELECT m.id FROM midia_manual m WHERE m.produto_id = c.id AND m.principal = 1) AS foto,
    (SELECT group_concat(nome, ' · ') FROM
        (SELECT DISTINCT s.nome FROM fontes s WHERE s.produto_id = c.id ORDER BY s.nome)
    ) AS fornecedores,
    (SELECT group_concat(codigo_original, ' · ') FROM
        (SELECT DISTINCT s.codigo_original FROM fontes s
         WHERE s.produto_id = c.id ORDER BY s.codigo_original)
    ) AS codigos,
    coalesce(
        (SELECT valor || coalesce(' ' || unidade, '') FROM atributo_manual
         WHERE produto_id = c.id AND campo = 'tensao'),
        (SELECT group_concat(x, ' / ') FROM
            (SELECT DISTINCT a.valor_lido || coalesce(' ' || a.unidade, '') AS x
             FROM origem_vinculada v JOIN atributo_fonte a ON a.ocorrencia_id = v.ocorrencia_id
             WHERE v.produto_id = c.id AND a.campo = 'tensao' AND a.revisado = 1))
    ) AS tensao
FROM catalogo c
WHERE (:categoria = '' OR c.categoria = :categoria)
  AND (:fornecedor = '' OR EXISTS (SELECT 1 FROM fontes s WHERE s.produto_id = c.id
                                   AND s.fornecedor_id = :fornecedor))
  AND (:tensao IS NULL OR EXISTS (
        SELECT 1 FROM tecnicos t WHERE t.produto_id = c.id AND t.campo = 'tensao'
        AND t.unidade = 'V' AND abs(t.valor_numerico - :tensao) < 1e-9))
  AND (:campo = '' OR EXISTS (
        SELECT 1 FROM tecnicos t WHERE t.produto_id = c.id AND t.campo = :campo
        AND t.unidade IS :unidade AND abs(t.valor_numerico - :medida) < 1e-9))
  AND ((:montadora = '' AND :modelo = '') OR EXISTS (
        SELECT 1 FROM veiculos a WHERE a.produto_id = c.id
        AND (:montadora = '' OR lower(a.montadora) = lower(:montadora))
        AND (:modelo = '' OR lower(a.modelo) = lower(:modelo))))
ORDER BY c.nome COLLATE NOCASE, c.codigo_etb
"""

_CHAVE = "upper(replace(replace(replace(:q, '.', ''), '-', ''), ' ', ''))"
_TEXTO_APLICACAO = (
    "coalesce(a.texto, trim(coalesce(a.montadora, '') || ' ' || coalesce(a.modelo, '')))"
)

_MOTIVOS = f"""
SELECT DISTINCT * FROM (
    SELECT id AS produto_id, 1 AS ordem, 'etb' AS tipo, NULL AS relacao, NULL AS marca,
           codigo_etb AS texto, NULL AS fornecedor, NULL AS pagina
    FROM catalogo WHERE codigo_etb = :q
    UNION ALL
    SELECT id, 2, 'nome', NULL, NULL, nome, NULL, NULL
    FROM catalogo WHERE instr(lower(nome), lower(:q)) > 0
    UNION ALL
    SELECT r.produto_id, 3, 'referencia', NULL, NULL, r.codigo_original, f.nome, NULL
    FROM referencia r JOIN fornecedor f ON f.id = r.fornecedor_id
    WHERE r.ativo = 1 AND r.codigo_original = :q
      AND (:fornecedor = '' OR r.fornecedor_id = :fornecedor)
    UNION ALL
    SELECT v.produto_id, 4, 'codigo', v.tipo, v.marca, v.codigo, f.nome, v.pagina
    FROM busca_codigos v JOIN fornecedor f ON f.id = v.fornecedor_id
    WHERE v.chave = {_CHAVE} AND {_DO_FORNECEDOR}
    UNION ALL
    SELECT a.produto_id, 5, 'aplicacao', NULL, NULL, {_TEXTO_APLICACAO}, NULL, NULL
    FROM aplicacao_manual a
    WHERE instr(lower(coalesce(a.montadora, '') || ' ' || coalesce(a.modelo, '') || ' '
                      || coalesce(a.texto, '')), lower(:q)) > 0
    UNION ALL
    SELECT v.produto_id, 6, 'aplicacao', NULL, NULL, {_TEXTO_APLICACAO}, f.nome, v.pagina
    FROM origem_vinculada v
    JOIN aplicacao_fonte a ON a.ocorrencia_id = v.ocorrencia_id
    JOIN fornecedor f ON f.id = v.fornecedor_id
    WHERE a.revisado = 1 AND {_DO_FORNECEDOR}
      AND instr(lower(coalesce(a.montadora, '') || ' ' || coalesce(a.modelo, '') || ' '
                      || coalesce(a.texto, '')), lower(:q)) > 0
)
ORDER BY produto_id, ordem, fornecedor, pagina, texto
"""


def fichas(parametros: dict) -> list[Row]:
    return banco().execute(_FICHAS, parametros).fetchall()


def motivos(q: str, fornecedor: str) -> list[Row]:
    return banco().execute(_MOTIVOS, {"q": q, "fornecedor": fornecedor}).fetchall()
