import pytest

from qualidade import conferir


def buscar(con, coluna, cnpj="A"):
    return dict(con.execute(
        f"SELECT trimestre, {coluna} FROM fato_indicador WHERE cnpj = ?", [cnpj]
    ).fetchall())


def test_quarto_trimestre_e_o_ano_menos_nove_meses(cvm):
    cvm.ano_completo()
    receita = buscar(cvm.rodar(), "receita")
    assert receita == {"2024T1": 100e3, "2024T2": 110e3, "2024T3": 120e3, "2024T4": 170e3}


def test_respeita_a_escala_da_moeda(cvm):
    cvm.ano_completo("A")
    cvm.ano_completo("B", escala="UNIDADE")
    con = cvm.rodar()
    assert buscar(con, "receita", "A")["2024T1"] == 100_000
    assert buscar(con, "receita", "B")["2024T1"] == 100


def test_banco_fica_de_fora(cvm):
    cvm.ano_completo("A")
    cvm.ano_completo("BANCO", descricao="Receitas de Intermediação Financeira")
    assert cvm.rodar().execute("SELECT cnpj FROM dim_empresa").fetchall() == [("A",)]


def test_usa_a_ultima_versao_e_ignora_o_penultimo(cvm):
    cvm.ano_completo()
    cvm.resultado("itr", "A", "2024-01-01", "2024-03-31", 999, versao=2)
    cvm.resultado("itr", "A", "2024-01-01", "2024-03-31", 1, versao=2, ordem="PENÚLTIMO")
    cvm.balanco("itr", "A", "2024-03-31")
    assert cvm.rodar().execute(
        "SELECT valor FROM resultado_trimestral WHERE conta = '3.01' AND month(fim) = 3"
    ).fetchall() == [(999_000,)]


def test_divida_liquida_e_liquidez(cvm):
    cvm.ano_completo()
    con = cvm.rodar()
    assert buscar(con, "divida_liquida")["2024T4"] == (200 - 80) * 1000
    assert buscar(con, "liquidez_corrente")["2024T4"] == 2


def test_marca_quem_perde_o_lucro_no_financeiro(cvm):
    cvm.ano_completo("A", operacional=10, financeiro=-2)
    cvm.ano_completo("B", operacional=10, financeiro=-15)
    con = cvm.rodar()
    assert buscar(con, "consumido_pelo_financeiro", "A")["2024T1"] is False
    assert buscar(con, "consumido_pelo_financeiro", "B")["2024T1"] is True


def test_sem_receita_nao_tem_margem_nem_entra_no_painel(cvm):
    cvm.ano_completo("A")
    cvm.resultado("itr", "B", "2024-01-01", "2024-03-31", 0)
    cvm.balanco("itr", "B", "2024-03-31")
    con = cvm.rodar()
    assert buscar(con, "margem_liquida", "B")["2024T1"] is None
    assert con.execute("SELECT cnpj FROM painel_empresa").fetchall() == [("A",)]


def test_qualidade_aprova_dado_certo(cvm):
    cvm.ano_completo()
    assert conferir(cvm.rodar()) == {"balanco_pct": 0, "soma_pct": 0}


def test_qualidade_barra_balanco_que_nao_fecha(cvm):
    cvm.ano_completo()
    cvm.resultado("itr", "B", "2024-01-01", "2024-03-31", 100)
    cvm.balanco("itr", "B", "2024-03-31", ativo=1000, passivo=900)
    with pytest.raises(ValueError, match="balanços"):
        conferir(cvm.rodar())


def test_remove_linha_repetida_igual(cvm):
    cvm.ano_completo()
    cvm.resultado("itr", "A", "2024-01-01", "2024-03-31", 100)
    con = cvm.rodar()
    assert con.execute("SELECT count(*) FROM conflitos").fetchone() == (0,)
    assert buscar(con, "receita")["2024T1"] == 100_000


def test_empresa_com_valores_em_conflito_fica_de_fora(cvm):
    cvm.ano_completo("A")
    cvm.ano_completo("B")
    cvm.resultado("itr", "B", "2024-01-01", "2024-03-31", 777)
    con = cvm.rodar()
    assert con.execute("SELECT cnpj FROM dim_empresa").fetchall() == [("A",)]
    with pytest.raises(ValueError, match="conflito"):
        conferir(con)
