-- junto as três demonstrações e fico só com as contas que uso
CREATE OR REPLACE TABLE contas AS
WITH linhas AS (
    SELECT *, CAST(DT_INI_EXERC AS DATE) AS inicio
    FROM read_csv('{pasta}/*_DRE_con_*.csv', delim = ';', quote = '', header = true,
                  all_varchar = true, encoding = 'latin-1', filename = true)
    UNION ALL BY NAME
    -- balanço é uma foto do dia, então não tem data de início
    SELECT *
    FROM read_csv(['{pasta}/*_BPA_con_*.csv', '{pasta}/*_BPP_con_*.csv'], delim = ';', quote = '',
                  header = true, all_varchar = true, encoding = 'latin-1', filename = true)
)
-- a CVM publica algumas linhas repetidas, então tiro as cópias idênticas com DISTINCT
SELECT DISTINCT
    CNPJ_CIA                                    AS cnpj,
    DENOM_CIA                                   AS nome,
    CASE WHEN filename LIKE '%dfp_cia%' THEN 'DFP' ELSE 'ITR' END AS documento,
    CAST(VERSAO AS INTEGER)                     AS versao,
    inicio,
    CAST(DT_FIM_EXERC AS DATE)                  AS fim,
    CD_CONTA                                    AS conta,
    DS_CONTA                                    AS descricao,
    -- algumas empresas informam em milhares e outras em reais
    CAST(VL_CONTA AS DOUBLE) * CASE ESCALA_MOEDA WHEN 'MIL' THEN 1000 ELSE 1 END AS valor
FROM linhas
WHERE ORDEM_EXERC = 'ÚLTIMO' -- o PENÚLTIMO é o período do ano anterior, repetido para comparação
  AND CD_CONTA IN (
      '3.01', '3.03', '3.05', '3.06', '3.11',
      '1', '1.01', '1.01.01', '1.01.02',
      '2', '2.01', '2.01.04', '2.02.01', '2.03'
  )
-- se a empresa reapresentou o documento, uso a última versão
QUALIFY rank() OVER (PARTITION BY cnpj, documento, fim ORDER BY versao DESC) = 1;

-- quando a mesma conta aparece com dois valores diferentes, separo aqui, porque não tenho como saber qual é o certo
CREATE OR REPLACE TABLE conflitos AS
SELECT cnpj, documento, inicio, fim, conta, count(*) AS valores
FROM contas
GROUP BY cnpj, documento, inicio, fim, conta
HAVING count(*) > 1;
