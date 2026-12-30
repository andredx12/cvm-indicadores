import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

COLUNAS = ("CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;GRUPO_DFP;MOEDA;ESCALA_MOEDA;ORDEM_EXERC;"
           "{ini}DT_FIM_EXERC;CD_CONTA;DS_CONTA;VL_CONTA;ST_CONTA_FIXA")
RECEITA = "Receita de Venda de Bens e/ou Serviços"


class Fabrica:
    """Monto arquivos no formato da CVM para testar sem internet."""

    def __init__(self, pasta):
        self.pasta = pasta
        self.linhas = {}

    def linha(self, arquivo, cnpj, ini, fim, conta, valor, descricao="x", versao=1,
              escala="MIL", ordem="ÚLTIMO"):
        inicio = f"{ini};" if ini else ""
        self.linhas.setdefault(arquivo, []).append(
            f"{cnpj};{fim};{versao};EMPRESA {cnpj};1;g;REAL;{escala};{ordem};"
            f"{inicio}{fim};{conta};{descricao};{valor}.0000000000;S"
        )

    def resultado(self, doc, cnpj, ini, fim, receita, operacional=10, financeiro=-2, lucro=5,
                  descricao=RECEITA, **extra):
        arquivo = f"{doc}_cia_aberta_DRE_con_{fim[:4]}.csv"
        for conta, valor, texto in (("3.01", receita, descricao), ("3.03", receita // 2, "x"),
                                    ("3.05", operacional, "x"), ("3.06", financeiro, "x"),
                                    ("3.11", lucro, "x")):
            self.linha(arquivo, cnpj, ini, fim, conta, valor, texto, **extra)

    def balanco(self, doc, cnpj, fim, ativo=1000, passivo=1000):
        for conta, valor in (("1", ativo), ("1.01", 400), ("1.01.01", 50), ("1.01.02", 30)):
            self.linha(f"{doc}_cia_aberta_BPA_con_{fim[:4]}.csv", cnpj, None, fim, conta, valor)
        for conta, valor in (("2", passivo), ("2.01", 200), ("2.01.04", 60), ("2.02.01", 140),
                             ("2.03", 300)):
            self.linha(f"{doc}_cia_aberta_BPP_con_{fim[:4]}.csv", cnpj, None, fim, conta, valor)

    def ano_completo(self, cnpj="A", **extra):
        """Crio receita de 100, 110, 120 e 170 nos quatro trimestres de 2024."""
        self.resultado("itr", cnpj, "2024-01-01", "2024-03-31", 100, **extra)
        self.resultado("itr", cnpj, "2024-04-01", "2024-06-30", 110, **extra)
        self.resultado("itr", cnpj, "2024-01-01", "2024-06-30", 210, **extra)
        self.resultado("itr", cnpj, "2024-07-01", "2024-09-30", 120, **extra)
        self.resultado("itr", cnpj, "2024-01-01", "2024-09-30", 330, lucro=15, **extra)
        self.resultado("dfp", cnpj, "2024-01-01", "2024-12-31", 500, lucro=8, **extra)
        for fim in ("2024-03-31", "2024-06-30", "2024-09-30"):
            self.balanco("itr", cnpj, fim)
        self.balanco("dfp", cnpj, "2024-12-31")

    def rodar(self):
        from pipeline import transformar

        for nome, linhas in self.linhas.items():
            cabecalho = COLUNAS.format(ini="DT_INI_EXERC;" if "DRE" in nome else "")
            texto = "\r\n".join([cabecalho, *linhas]) + "\r\n"
            (self.pasta / nome).write_bytes(texto.encode("latin-1"))
        con = duckdb.connect()
        transformar(con, self.pasta)
        return con


@pytest.fixture
def cvm(tmp_path):
    return Fabrica(tmp_path)
