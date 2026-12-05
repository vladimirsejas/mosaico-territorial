"""Testes de validação de códigos municipais."""

import pytest

from mosaico_territorial.normalizacao import normalizar_codigo_ibge_municipio


def test_normaliza_espacos_sem_alterar_codigo() -> None:
    assert normalizar_codigo_ibge_municipio(" 3543907 ") == "3543907"


@pytest.mark.parametrize("codigo", [None, "", "354390", "35439070", "35A3907"])
def test_rejeita_codigo_invalido(codigo) -> None:
    with pytest.raises(ValueError):
        normalizar_codigo_ibge_municipio(codigo)
