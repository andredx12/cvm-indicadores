import duckdb

import pipeline


def test_pipeline_completo_publica_o_banco(cvm, tmp_path, monkeypatch, capsys):
    cvm.ano_completo()
    cvm.rodar()  # gravo os arquivos na pasta temporária
    banco = tmp_path / "gold" / "cvm.duckdb"
    monkeypatch.setattr(pipeline, "PASTA_RAW", cvm.pasta)
    monkeypatch.setattr(pipeline, "BANCO", banco)
    monkeypatch.setattr("sys.argv", ["pipeline.py", "--sem-baixar"])

    pipeline.main()

    assert "2024T4" in capsys.readouterr().out
    with duckdb.connect(str(banco), read_only=True) as con:
        tabelas = {t for (t,) in con.execute("SHOW TABLES").fetchall()}
        assert tabelas == set(pipeline.TABELAS_FINAIS)
