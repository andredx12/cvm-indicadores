"""Confiro os dados com regras da própria contabilidade."""

# conto as empresas com dois valores diferentes para a mesma conta, que deixo fora da análise
CONFLITOS = "SELECT count(DISTINCT cnpj) FROM conflitos"
EMPRESAS = "SELECT count(DISTINCT cnpj) FROM contas"

# confiro se o ativo é igual a passivo mais patrimônio (tolero R$ 5 mil de arredondamento)
BALANCO = """
    SELECT 100.0 * count(*) FILTER (abs(ativo - passivo_total) > 5000) / count(*)
    FROM fato_indicador
"""

# confiro se a soma dos três trimestres informados bate com o acumulado de 9 meses
SOMA_TRIMESTRES = """
    WITH soma AS (
        SELECT cnpj, year(fim) AS ano, conta, sum(valor) AS valor
        FROM resultado_trimestral
        WHERE month(fim) < 12 AND conta IN ('3.01', '3.11')
        GROUP BY ALL HAVING count(*) = 3
    )
    SELECT 100.0 * count(*) FILTER (
        abs(s.valor - c.valor) > greatest(5000, 0.01 * abs(c.valor))
    ) / count(*)
    FROM soma s
    JOIN contas c ON c.cnpj = s.cnpj AND c.conta = s.conta AND c.documento = 'ITR'
     AND c.inicio = make_date(s.ano, 1, 1) AND c.fim = make_date(s.ano, 9, 30)
"""


def conferir(con):
    def valor(sql):
        return con.execute(sql).fetchall()[0][0] or 0

    conflitos, empresas = valor(CONFLITOS), valor(EMPRESAS)
    balanco, soma = valor(BALANCO), valor(SOMA_TRIMESTRES)
    print(f"Empresas fora por valores em conflito na fonte: {conflitos} de {empresas}")
    print(f"Balanços que não fecham: {balanco:.2f}%")
    print(f"Trimestres que não somam o acumulado de 9 meses: {soma:.1f}%")

    if conflitos > 0.02 * empresas:
        raise ValueError("Mais de 2% das empresas têm conflito, a chave pode estar errada")
    if balanco > 1:
        raise ValueError("Mais de 1% dos balanços não fecha, a leitura pode estar errada")
    # essa diferença existe quando a empresa corrige um trimestre anterior, então só aviso
    return {"balanco_pct": balanco, "soma_pct": soma}
