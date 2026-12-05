"""Decomposição de Arriaga da diferença de esperança de vida entre dois períodos.

Para tábuas abreviadas, atribui a diferença e0(2) - e0(1) às faixas etárias (efeito direto
mais efeito indireto e de interação, Arriaga 1984; Preston, Heuveline e Guillot, 2001).
A soma das contribuições é exatamente a diferença entre as duas esperanças de vida.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from mosaico_territorial.motores.sobrevivencia import (
    FAIXAS_CONTRIBUICAO,
    GRUPOS_LARGURA,
    NUM_GRUPOS,
    _separacao_infantil,
)


def _tabua(obitos: Sequence[float], pessoas_ano: Sequence[float], sexo: str):
    """Devolve l (sobreviventes, raiz 1), L (anos vividos), T e e0 de uma tábua abreviada."""
    d = np.asarray(obitos, dtype=float)
    py = np.asarray(pessoas_ano, dtype=float)
    if d.shape != (NUM_GRUPOS,) or py.shape != (NUM_GRUPOS,):
        raise ValueError(f"São necessários {NUM_GRUPOS} grupos etários.")
    if np.any(py <= 0) or d[-1] <= 0:
        raise ValueError(
            "Tábua não calculável: pessoas-ano não positivas ou grupo aberto sem óbitos."
        )
    m = d / py
    n = np.array(GRUPOS_LARGURA[:-1], dtype=float)
    a = np.empty(NUM_GRUPOS - 1)
    a0, a1 = _separacao_infantil(np.array([m[0]]), sexo)
    a[0], a[1] = a0[0], a1[0]
    a[2:] = n[2:] / 2.0
    q = np.minimum(1.0, n * m[:-1] / (1.0 + (n - a) * m[:-1]))
    surv = np.ones(NUM_GRUPOS)
    surv[1:] = np.cumprod(1.0 - q)
    anos = np.empty(NUM_GRUPOS)
    anos[:-1] = n * surv[1:] + a * (surv[:-1] - surv[1:])
    anos[-1] = surv[-1] / m[-1]
    tx = np.cumsum(anos[::-1])[::-1]
    return surv, anos, tx, float(tx[0] / surv[0])


def decomposicao_arriaga(
    obitos_1: Sequence[float],
    pessoas_ano_1: Sequence[float],
    obitos_2: Sequence[float],
    pessoas_ano_2: Sequence[float],
    sexo: str,
) -> dict[str, float]:
    """Contribuição de cada faixa etária para e0(2) - e0(1), em anos.

    O período 1 é a referência. Valores negativos reduzem a esperança de vida do período 2
    em relação ao 1. Devolve também ``total`` e ``e0_1``, ``e0_2``.
    """
    l1, L1, T1, e1 = _tabua(obitos_1, pessoas_ano_1, sexo)
    l2, L2, T2, e2 = _tabua(obitos_2, pessoas_ano_2, sexo)
    contrib = np.empty(NUM_GRUPOS)
    for i in range(NUM_GRUPOS - 1):
        direto = l1[i] * (L2[i] / l2[i] - L1[i] / l1[i])
        indireto = T2[i + 1] * (l1[i] / l2[i] - l1[i + 1] / l2[i + 1])
        contrib[i] = direto + indireto
    contrib[-1] = l1[-1] * (T2[-1] / l2[-1] - T1[-1] / l1[-1])
    saida = {nome: float(contrib[a:b].sum()) for nome, (a, b) in FAIXAS_CONTRIBUICAO.items()}
    saida["total"] = float(contrib.sum())
    saida["e0_1"], saida["e0_2"] = e1, e2
    return saida
