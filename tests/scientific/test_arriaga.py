"""A decomposição de Arriaga fecha exatamente a diferença entre as duas esperanças de vida."""

import numpy as np
import pytest

from mosaico_territorial.motores.arriaga import decomposicao_arriaga
from mosaico_territorial.motores.sobrevivencia import tabua_de_vida

IDADES = np.array([0, 1, *range(5, 85, 5)], dtype=float)


def _mundo(escala: float, extra_idosos: float = 1.0):
    py = np.full(18, 100_000.0)
    taxa = escala * 0.0004 * np.exp(0.085 * IDADES)
    taxa[0] = escala * 0.012
    taxa[1] = escala * 0.0006
    taxa[-1] = min(taxa[-1] * extra_idosos, 0.9)
    return taxa * py, py


@pytest.mark.parametrize("sexo", ["1", "2"])
def test_soma_das_contribuicoes_e_a_diferenca(sexo):
    d1, py1 = _mundo(1.0)
    d2, py2 = _mundo(1.2, extra_idosos=1.1)
    r = decomposicao_arriaga(d1, py1, d2, py2, sexo)
    dif = tabua_de_vida(d2, py2, sexo)[0] - tabua_de_vida(d1, py1, sexo)[0]
    assert np.isclose(r["total"], dif, atol=1e-9)
    assert np.isclose(r["e0_2"] - r["e0_1"], dif, atol=1e-9)
    faixas = [v for k, v in r.items() if k not in {"total", "e0_1", "e0_2"}]
    assert np.isclose(sum(faixas), r["total"], atol=1e-9)


def test_mais_mortalidade_so_em_idosos_so_pesa_nos_idosos():
    d1, py1 = _mundo(1.0)
    d2 = d1.copy()
    d2[13:] *= 1.3
    r = decomposicao_arriaga(d1, py1, d2, py1, "2")
    assert r["65 anos ou mais"] < 0
    assert abs(r["0 anos"]) < 0.05 * abs(r["65 anos ou mais"])


def test_periodos_iguais_dao_zero():
    d1, py1 = _mundo(1.0)
    assert abs(decomposicao_arriaga(d1, py1, d1, py1, "1")["total"]) < 1e-12
