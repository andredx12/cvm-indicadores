import sys
from pathlib import Path

import duckdb

from baixar import baixar
from qualidade import conferir

RAIZ = Path(__file__).parents[1]
PASTA_RAW = RAIZ / "data" / "raw"
BANCO = RAIZ / "data" / "gold" / "cvm.duckdb"
TABELAS_FINAIS = ("dim_empresa", "fato_indicador", "painel_empresa", "resumo_trimestral")


def transformar(con, pasta_raw):
    for arquivo in sorted((RAIZ / "sql").glob("*.sql")):
        con.execute(arquivo.read_text(encoding="utf-8").replace("{pasta}", Path(pasta_raw).as_posix()))
        print(f"{arquivo.name}: ok")


def publicar(con, banco):
    """Gravo só as tabelas finais, para o banco publicado ficar pequeno."""
    banco.parent.mkdir(parents=True, exist_ok=True)
    banco.unlink(missing_ok=True)
    con.execute(f"ATTACH '{banco.as_posix()}' AS final")
    for tabela in TABELAS_FINAIS:
        con.execute(f"CREATE TABLE final.{tabela} AS SELECT * FROM {tabela}")
    con.execute("DETACH final")


def main():
    # com --sem-baixar eu reaproveito os arquivos que já estão na pasta
    if "--sem-baixar" not in sys.argv:
        baixar(PASTA_RAW)
    con = duckdb.connect()
    transformar(con, PASTA_RAW)
    conferir(con)
    publicar(con, BANCO)
    for tabela in TABELAS_FINAIS:
        linhas = con.execute(f"SELECT count(*) FROM {tabela}").fetchall()[0][0]
        print(f"{tabela}: {linhas} linhas")
    resumo = con.execute("SELECT * EXCLUDE fim FROM resumo_trimestral ORDER BY trimestre").df()
    print(resumo.to_string(index=False))


if __name__ == "__main__":
    main()
