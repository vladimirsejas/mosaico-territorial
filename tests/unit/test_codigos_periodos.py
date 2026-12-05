import pytest

from mosaico_territorial.normalizacao.codigos import (
    digito_verificador_municipio,
    municipio_seis_para_sete,
    padronizar_codigo,
    validar_municipio_ibge,
)
from mosaico_territorial.normalizacao.periodos import ler_periodo


def test_codigo_artefato_decimal_e_espacos():
    assert padronizar_codigo(" 3543907.0 ", tamanho=7) == "3543907"


def test_zeros_a_esquerda_so_com_numero_e_preencher():
    assert padronizar_codigo(1100015, tamanho=7) == "1100015"
    assert padronizar_codigo(12345, tamanho=7, preencher=True) == "0012345"
    with pytest.raises(ValueError):
        padronizar_codigo("12345", tamanho=7, preencher=True)


@pytest.mark.parametrize("ruim", [None, float("nan"), "", "12a", "35-43"])
def test_codigo_recusa_invalidos(ruim):
    with pytest.raises(ValueError):
        padronizar_codigo(ruim)


def test_digito_verificador_conhecidos():
    assert digito_verificador_municipio("354390") == 7  # Rio Claro
    assert digito_verificador_municipio("355030") == 8  # São Paulo
    assert municipio_seis_para_sete("110001") == "1100015"
    assert validar_municipio_ibge("3550308") == "3550308"
    with pytest.raises(ValueError):
        validar_municipio_ibge("3550309")


def test_periodos():
    p = ler_periodo("2022-2024")
    assert p.rotulo() == "2022-2024" and p.dias == 1096
    assert ler_periodo("2022").rotulo() == "2022"
    a, b = ler_periodo("2022"), ler_periodo("2023")
    assert a.adjacente(b) and not a.sobrepoe(b) and a.interseccao(b) is None
    assert ler_periodo("2022-2024").contem(a)
    assert ler_periodo("2022-03-01/2022-06-30").interseccao(a).dias == 122
    with pytest.raises(ValueError):
        ler_periodo("depois")
    with pytest.raises(ValueError):
        ler_periodo("2024-2022")
