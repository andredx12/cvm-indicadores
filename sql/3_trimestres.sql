-- calculo o resultado por trimestre. Do 1º ao 3º a empresa já informa os 3 meses no ITR
CREATE OR REPLACE TABLE resultado_trimestral AS
WITH base AS (
    SELECT c.* FROM contas c JOIN dim_empresa USING (cnpj)
    WHERE c.conta LIKE '3.%'
),

informado AS (
    SELECT cnpj, fim, conta, valor
    FROM base
    WHERE documento = 'ITR'
      AND inicio = date_trunc('quarter', fim)
      AND fim = last_day(fim)
      AND month(fim) IN (3, 6, 9)
),

-- o 4º trimestre não é publicado, então faço o ano inteiro menos os 9 primeiros meses
quarto AS (
    SELECT ano.cnpj, ano.fim, ano.conta, ano.valor - nove.valor AS valor
    FROM base ano
    JOIN base nove
      ON  nove.cnpj = ano.cnpj
      AND nove.conta = ano.conta
      AND nove.documento = 'ITR'
      AND nove.inicio = ano.inicio
      AND nove.fim = make_date(year(ano.fim), 9, 30)
    WHERE ano.documento = 'DFP'
      AND ano.inicio = make_date(year(ano.fim), 1, 1)
      AND ano.fim = make_date(year(ano.fim), 12, 31)
)

SELECT * FROM informado
UNION ALL
SELECT * FROM quarto;
