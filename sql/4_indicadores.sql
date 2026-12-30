CREATE OR REPLACE TABLE fato_indicador AS
WITH resultado AS (
    SELECT
        cnpj, fim,
        max(valor) FILTER (conta = '3.01') AS receita,
        max(valor) FILTER (conta = '3.03') AS lucro_bruto,
        max(valor) FILTER (conta = '3.05') AS resultado_operacional,
        max(valor) FILTER (conta = '3.06') AS resultado_financeiro,
        max(valor) FILTER (conta = '3.11') AS lucro_liquido
    FROM resultado_trimestral
    GROUP BY cnpj, fim
),

balanco AS (
    SELECT
        cnpj, fim,
        max(valor) FILTER (conta = '1')       AS ativo,
        max(valor) FILTER (conta = '2')       AS passivo_total,
        max(valor) FILTER (conta = '1.01')    AS ativo_circulante,
        max(valor) FILTER (conta = '2.01')    AS passivo_circulante,
        max(valor) FILTER (conta = '2.03')    AS patrimonio,
        -- somo caixa com aplicações, e dívida de curto mais longo prazo
        sum(valor) FILTER (conta IN ('1.01.01', '1.01.02')) AS caixa,
        sum(valor) FILTER (conta IN ('2.01.04', '2.02.01')) AS divida
    FROM contas
    -- pego março a setembro do ITR e dezembro do DFP
    WHERE inicio IS NULL
      AND documento = CASE WHEN month(fim) = 12 THEN 'DFP' ELSE 'ITR' END
    GROUP BY cnpj, fim
)

SELECT
    r.*,
    b.* EXCLUDE (cnpj, fim),
    year(r.fim) || 'T' || quarter(r.fim)                    AS trimestre,
    b.divida - b.caixa                                      AS divida_liquida,
    -- só calculo margem com receita positiva, senão ela não faz sentido
    CASE WHEN r.receita > 0 THEN r.lucro_bruto / r.receita END           AS margem_bruta,
    CASE WHEN r.receita > 0 THEN r.resultado_operacional / r.receita END AS margem_operacional,
    CASE WHEN r.receita > 0 THEN r.lucro_liquido / r.receita END         AS margem_liquida,
    CASE WHEN b.passivo_circulante > 0
         THEN b.ativo_circulante / b.passivo_circulante END              AS liquidez_corrente,
    -- marco quem opera no azul, mas o resultado financeiro (juros e câmbio) come tudo
    r.resultado_operacional > 0
        AND r.resultado_operacional + r.resultado_financeiro < 0         AS consumido_pelo_financeiro
FROM resultado r
JOIN balanco b USING (cnpj, fim);
