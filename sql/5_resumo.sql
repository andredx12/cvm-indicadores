-- comparo sempre as mesmas empresas: só entra quem tem receita em todos os trimestres,
-- senão a mudança poderia vir de quem entrou ou saiu da bolsa
CREATE OR REPLACE TABLE painel_empresa AS
SELECT cnpj
FROM fato_indicador
WHERE receita > 0
GROUP BY cnpj
HAVING count(*) = (SELECT count(DISTINCT fim) FROM fato_indicador);

CREATE OR REPLACE TABLE resumo_trimestral AS
SELECT
    trimestre,
    fim,
    count(*)                                                   AS empresas,
    round(100 * avg(CAST(lucro_liquido < 0 AS INTEGER)), 1)      AS pct_prejuizo,
    round(100 * avg(CAST(consumido_pelo_financeiro AS INTEGER)), 1)    AS pct_consumido_pelo_financeiro,
    round(100 * median(margem_operacional), 1)                 AS margem_operacional_mediana,
    round(100 * median(margem_liquida), 1)                     AS margem_liquida_mediana,
    round(median(liquidez_corrente), 2)                        AS liquidez_mediana
FROM fato_indicador
JOIN painel_empresa USING (cnpj)
GROUP BY trimestre, fim
ORDER BY fim;
