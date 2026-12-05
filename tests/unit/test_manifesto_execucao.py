"""Testes do manifesto de execução."""

import pytest

from mosaico_territorial.contratos import Execucao
from mosaico_territorial.procedencia import (
    commit_git_atual,
    criar_manifesto_execucao,
    versoes_dependencias,
)


def test_manifesto_liga_entradas_saidas_e_parametros(tmp_path) -> None:
    entrada = tmp_path / "obitos.csv"
    entrada.write_text("a,b\n1,2\n", encoding="utf-8")
    saida = tmp_path / "indicadores.csv"
    saida.write_text("x\n1\n", encoding="utf-8")
    execucao = Execucao(versao_software="0.1.0", parametros={"simulacoes": 200, "semente": 1})

    manifesto = criar_manifesto_execucao(execucao, [entrada], [saida], pasta_git=tmp_path)

    assert manifesto.execucao.parametros["semente"] == 1
    assert manifesto.entradas[0].nome_arquivo == "obitos.csv"
    assert manifesto.saidas[0].nome_arquivo == "indicadores.csv"
    assert manifesto.entradas[0].sha256 != manifesto.saidas[0].sha256
    assert manifesto.commit_git is None  # pasta temporária não é repositório Git
    assert "pandas" in manifesto.dependencias


def test_exige_ao_menos_uma_entrada(tmp_path) -> None:
    with pytest.raises(ValueError):
        criar_manifesto_execucao(Execucao(versao_software="0.1.0"), [])


def test_mudar_a_entrada_muda_o_hash(tmp_path) -> None:
    entrada = tmp_path / "e.csv"
    entrada.write_text("a\n1\n", encoding="utf-8")
    exec_ = Execucao(versao_software="0.1.0")
    antes = criar_manifesto_execucao(exec_, [entrada]).entradas[0].sha256
    entrada.write_text("a\n2\n", encoding="utf-8")
    depois = criar_manifesto_execucao(exec_, [entrada]).entradas[0].sha256
    assert antes != depois


def test_pacote_ausente_nao_quebra() -> None:
    assert versoes_dependencias(["pacote-que-nao-existe-xyz"]) == {
        "pacote-que-nao-existe-xyz": "nao-instalado"
    }


def test_commit_fora_de_repositorio(tmp_path) -> None:
    assert commit_git_atual(tmp_path) is None
