"""Validação com dados reais: microrregião de Rio Claro (SP) contra o EXPVIDA.

Compara 12 estimativas de e0 (6 períodos x 2 sexos), recalculadas pelo Mosaico
Territorial a partir de óbitos e pessoas-ano por faixa etária, com os valores
publicados pelo EXPVIDA. A tolerância cobre o arredondamento a 4 casas.
"""

import csv
from datetime import date
from pathlib import Path

import pytest

from mosaico_territorial.indicadores import calcular_esperanca_vida_ao_nascer

PASTA = Path(__file__).resolve().parent.parent / "fixtures"
TOLERANCIA = 0.000051
CODIGO_MICRORREGIAO = "35026"


def _ler(nome: str) -> list[dict[str, str]]:
    with (PASTA / nome).open(encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


TAXAS = _ler("expvida_microrregiao_rio_claro_taxas.csv")
REFERENCIA = _ler("expvida_microrregiao_rio_claro_referencia.csv")


def test_fixture_tem_as_12_combinacoes_de_periodo_e_sexo() -> None:
    assert len(REFERENCIA) == 12
    assert {linha["codigo"] for linha in REFERENCIA} == {CODIGO_MICRORREGIAO}


@pytest.mark.parametrize("ref", REFERENCIA, ids=lambda r: f"{r['periodo']}-sexo{r['sexo']}")
def test_e0_reproduz_o_expvida(ref: dict[str, str]) -> None:
    faixas = sorted(
        (
            linha
            for linha in TAXAS
            if linha["periodo"] == ref["periodo"] and linha["sexo"] == ref["sexo"]
        ),
        key=lambda linha: int(linha["idade_inicio"]),
    )
    assert len(faixas) == 18

    resultado = calcular_esperanca_vida_ao_nascer(
        [float(f["obitos"]) for f in faixas],
        [float(f["pessoas_ano"]) for f in faixas],
        territorio_codigo=CODIGO_MICRORREGIAO,
        nivel_geografico="microrregiao",
        periodo_inicio=date(2000, 1, 1),
        periodo_fim=date(2000, 12, 31),
        sexo=ref["sexo"],
        fontes=("SIM", "POPSVS"),
    )

    assert not resultado.suprimido
    assert resultado.valor == pytest.approx(float(ref["e0"]), abs=TOLERANCIA)
    assert resultado.limite_inferior < resultado.valor < resultado.limite_superior
