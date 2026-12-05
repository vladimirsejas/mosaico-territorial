"""Testes do contrato Resultado."""

from datetime import date

import pytest
from pydantic import ValidationError

from mosaico_territorial.contratos import Resultado

BASE = dict(
    indicador_id="e0",
    territorio_codigo="3543907",
    nivel_geografico="municipio",
    periodo_inicio=date(2019, 1, 1),
    periodo_fim=date(2019, 12, 31),
    unidade="anos",
    fontes=("SIM", "POPSVS"),
    metodo="tabua_de_vida",
    versao_metodo="1",
)


def criar(**mudancas) -> Resultado:
    return Resultado(**{**BASE, **mudancas})


def test_resultado_estimado_valido() -> None:
    r = criar(natureza="estimado", valor=78.1, limite_inferior=77.4, limite_superior=78.8)
    assert r.valor == 78.1


def test_resultado_observado_sem_incerteza_e_valido() -> None:
    assert criar(natureza="observado", valor=120.0, denominador=1000.0).valor == 120.0


def test_estimado_exige_limites() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="estimado", valor=78.1)


def test_valor_fora_dos_limites() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="estimado", valor=80.0, limite_inferior=77.0, limite_superior=78.0)


def test_apenas_um_limite_e_rejeitado() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="estimado", valor=78.0, limite_inferior=77.0)


@pytest.mark.parametrize("denominador", [0.0, -5.0])
def test_denominador_invalido_exige_supressao(denominador: float) -> None:
    with pytest.raises(ValidationError):
        criar(natureza="observado", valor=1.0, denominador=denominador)


def test_periodo_invertido() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="observado", valor=1.0, periodo_fim=date(2018, 1, 1))


def test_valor_nao_finito() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="observado", valor=float("nan"))


def test_suprimido_nao_tem_valor_e_exige_motivo() -> None:
    r = criar(natureza="estimado", suprimido=True, motivo_supressao="denominador insuficiente")
    assert r.valor is None
    with pytest.raises(ValidationError):
        criar(natureza="estimado", suprimido=True)
    with pytest.raises(ValidationError):
        criar(natureza="estimado", suprimido=True, valor=1.0, motivo_supressao="x")


def test_nao_suprimido_exige_valor_e_nao_aceita_motivo() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="observado")
    with pytest.raises(ValidationError):
        criar(natureza="observado", valor=1.0, motivo_supressao="x")


def test_fonte_obrigatoria() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="observado", valor=1.0, fontes=())
    with pytest.raises(ValidationError):
        criar(natureza="observado", valor=1.0, fontes=("  ",))


def test_natureza_desconhecida() -> None:
    with pytest.raises(ValidationError):
        criar(natureza="chute", valor=1.0)
