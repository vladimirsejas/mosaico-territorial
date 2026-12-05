"""Testes do manifesto de arquivos."""

import hashlib

import pytest

from mosaico_territorial.procedencia import criar_manifesto_arquivo
from mosaico_territorial.procedencia.manifesto import calcular_sha256


def test_calcula_sha256_conhecido(tmp_path) -> None:
    arquivo = tmp_path / "entrada.csv"
    conteudo = b"codigo,valor\n3543907,12\n"
    arquivo.write_bytes(conteudo)

    assert calcular_sha256(arquivo) == hashlib.sha256(conteudo).hexdigest()


def test_manifesto_registra_tamanho_hash_e_versao(tmp_path) -> None:
    arquivo = tmp_path / "entrada.csv"
    arquivo.write_text("a,b\n1,2\n", encoding="utf-8")

    manifesto = criar_manifesto_arquivo(
        arquivo,
        caminho_relativo="data/raw/entrada.csv",
    )

    assert manifesto.nome_arquivo == "entrada.csv"
    assert manifesto.caminho_relativo == "data/raw/entrada.csv"
    assert manifesto.tamanho_bytes == arquivo.stat().st_size
    assert len(manifesto.sha256) == 64
    assert manifesto.versao_software == "0.1.0"
    assert manifesto.registrado_em.tzinfo is not None


def test_manifesto_rejeita_arquivo_inexistente(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        criar_manifesto_arquivo(tmp_path / "ausente.csv")


def test_hash_muda_quando_conteudo_muda(tmp_path) -> None:
    arquivo = tmp_path / "entrada.csv"
    arquivo.write_text("versao 1", encoding="utf-8")
    primeiro = calcular_sha256(arquivo)

    arquivo.write_text("versao 2", encoding="utf-8")
    segundo = calcular_sha256(arquivo)

    assert primeiro != segundo
