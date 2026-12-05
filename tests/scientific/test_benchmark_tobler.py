"""Concordância com o tobler e ganho do peso por população auxiliar (verdade sintética)."""

import numpy as np
import pytest

pytest.importorskip("tobler")

from scripts.benchmark_sintetico import uma_replica  # noqa: E402


def _por_metodo(linhas):
    return {x["metodo"]: x for x in linhas}


def test_areal_igual_ao_tobler():
    m = _por_metodo(uma_replica(7, 0.5))
    assert np.isclose(m["areal"]["wape"], m["tobler_areal"]["wape"], atol=1e-9)


def test_populacao_auxiliar_vence_areal_em_mundo_concentrado():
    m = _por_metodo(uma_replica(7, 0.8))
    assert m["populacao_auxiliar"]["wape"] < 0.5 * m["areal"]["wape"]


def test_todos_conservam_o_total():
    for x in uma_replica(7, 0.5):
        assert x["conservacao"] < 1e-6
