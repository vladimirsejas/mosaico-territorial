"""Testes dos contratos básicos do domínio."""

import pytest
from pydantic import ValidationError

from mosaico_territorial.contratos import FonteDados, Indicador, Territorio


def test_cria_territorio_com_codigo_textual() -> None:
    territorio = Territorio(
        codigo="3543907",
        nome="Rio Claro",
        nivel="municipio",
    )

    assert territorio.codigo == "3543907"
    assert territorio.sistema_codigo == "IBGE"


def test_rejeita_territorio_sem_codigo() -> None:
    with pytest.raises(ValidationError):
        Territorio(codigo="", nome="Rio Claro", nivel="municipio")


def test_cria_fonte_de_dados() -> None:
    fonte = FonteDados(
        identificador="sim",
        nome="Sistema de Informações sobre Mortalidade",
        instituicao="Ministério da Saúde",
    )

    assert fonte.identificador == "sim"


def test_cria_definicao_de_indicador() -> None:
    indicador = Indicador(
        identificador="expectativa_vida",
        nome="Expectativa de vida ao nascer",
        descricao="Indicador sintético de sobrevivência.",
        unidade="anos",
        metodo="tabua_de_vida",
        versao_metodo="1",
    )

    assert indicador.unidade == "anos"
