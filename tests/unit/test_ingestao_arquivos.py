"""Testes dos adaptadores de arquivos."""

import pandas as pd
import pytest

from mosaico_territorial.ingestao import inspecionar_tabela, ler_tabela


def test_csv_preserva_zeros_a_esquerda_em_codigo(tmp_path) -> None:
    arquivo = tmp_path / "municipios.csv"
    arquivo.write_text("CODMUN,nome\n03503307,Rio Claro\n", encoding="utf-8")

    tabela = ler_tabela(arquivo)

    assert tabela.loc[0, "CODMUN"] == "03503307"
    assert str(tabela["CODMUN"].dtype) == "string"


def test_csv_preserva_coluna_de_codigo_informada(tmp_path) -> None:
    arquivo = tmp_path / "dados.csv"
    arquivo.write_text("id_local,valor\n00042,7\n", encoding="utf-8")

    tabela = ler_tabela(arquivo, colunas_codigo=["id_local"])

    assert tabela.loc[0, "id_local"] == "00042"


def test_rejeita_coluna_de_codigo_inexistente(tmp_path) -> None:
    arquivo = tmp_path / "dados.csv"
    arquivo.write_text("valor\n7\n", encoding="utf-8")

    with pytest.raises(ValueError, match="não encontradas"):
        ler_tabela(arquivo, colunas_codigo=["CODMUN"])


def test_le_parquet_e_preserva_codigo(tmp_path) -> None:
    arquivo = tmp_path / "dados.parquet"
    pd.DataFrame({"CODMUN": ["03503307"], "obitos": [12]}).to_parquet(arquivo)

    tabela = ler_tabela(arquivo)

    assert tabela.loc[0, "CODMUN"] == "03503307"
    assert tabela.loc[0, "obitos"] == 12


def test_rejeita_arquivo_vazio(tmp_path) -> None:
    arquivo = tmp_path / "vazio.csv"
    arquivo.write_text("codigo,valor\n", encoding="utf-8")

    with pytest.raises(ValueError, match="não contém registros"):
        ler_tabela(arquivo)


def test_inspecao_resume_estrutura_sem_alterar_tabela() -> None:
    tabela = pd.DataFrame({"codigo": ["01", "02"], "valor": [1, None]})

    resumo = inspecionar_tabela(tabela)

    assert resumo["linhas"] == 2
    assert resumo["colunas"] == 2
    assert resumo["nulos_por_coluna"] == {"codigo": 0, "valor": 1}
    assert resumo["duplicatas"] == 0
