"""Testes da interface de linha de comando."""

from typer.testing import CliRunner

from mosaico_territorial.cli import app

runner = CliRunner()


def test_comando_version() -> None:
    resultado = runner.invoke(app, ["version"])

    assert resultado.exit_code == 0
    assert "Mosaico Territorial 0.1.0" in resultado.stdout


def test_comando_inspecionar_csv(tmp_path) -> None:
    arquivo = tmp_path / "entrada.csv"
    arquivo.write_text("CODMUN,obitos\n3543907,10\n", encoding="utf-8")

    resultado = runner.invoke(app, ["inspecionar", str(arquivo)])

    assert resultado.exit_code == 0
    assert '"linhas": 1' in resultado.stdout
    assert '"CODMUN"' in resultado.stdout


def test_comando_manifesto(tmp_path) -> None:
    arquivo = tmp_path / "entrada.csv"
    arquivo.write_text("a,b\n1,2\n", encoding="utf-8")

    resultado = runner.invoke(app, ["manifesto", str(arquivo)])

    assert resultado.exit_code == 0
    assert '"sha256"' in resultado.stdout
