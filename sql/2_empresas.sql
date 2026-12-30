-- bancos e seguradoras usam outro plano de contas: a 3.05 deles não é resultado operacional.
-- eu separo pela descrição da conta de receita
CREATE OR REPLACE TABLE dim_empresa AS
SELECT
    cnpj,
    arg_max(nome, fim) AS nome
FROM contas
WHERE conta = '3.01'
  -- deixo de fora quem tem valores em conflito na fonte
  AND cnpj NOT IN (SELECT cnpj FROM conflitos)
GROUP BY cnpj
HAVING bool_and(descricao = 'Receita de Venda de Bens e/ou Serviços');
