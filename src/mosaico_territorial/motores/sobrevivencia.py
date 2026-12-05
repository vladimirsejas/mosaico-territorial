"""Motor de sobrevivência: tábua de vida abreviada com incerteza.

Implementação própria do Mosaico Territorial, escrita com numpy a partir do método
demográfico clássico (tábua abreviada de Chiang, com os fatores de separação
de Coale-Demeny para as idades 0 e 1-4, publicados em Preston, Heuveline e
Guillot, "Demography", 2001). A incerteza vem de simulação de Poisson dos
óbitos observados.

Grupos etários: 0, 1-4, 5-9, ..., 75-79 e 80+ (18 grupos).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

GRUPOS_INICIO: tuple[int, ...] = (0, 1, *range(5, 85, 5))
GRUPOS_LARGURA: tuple[int, ...] = (1, 4) + (5,) * 15 + (0,)  # 0 marca o grupo aberto (80+)
NUM_GRUPOS = len(GRUPOS_INICIO)

_LIMITE_M0 = 0.107


@dataclass(frozen=True)
class EstimativaE0:
    """Expectativa de vida ao nascer com intervalo de 95%."""

    e0: float
    inferior: float
    superior: float
    simulacoes_validas: int


def _separacao_infantil(m0: np.ndarray, sexo: str) -> tuple[np.ndarray, np.ndarray]:
    """Fatores de separação a0 (idade 0) e a1 (1-4) de Coale-Demeny, por sexo."""
    if sexo == "1":
        alto0, alto1 = 0.330, 1.352
        baixo0 = 0.045 + 2.684 * m0
        baixo1 = 1.651 - 2.816 * m0
    else:
        alto0, alto1 = 0.350, 1.361
        baixo0 = 0.053 + 2.800 * m0
        baixo1 = 1.522 - 1.518 * m0
    alto = m0 >= _LIMITE_M0
    return np.where(alto, alto0, baixo0), np.where(alto, alto1, baixo1)


def tabua_de_vida(obitos: np.ndarray, pessoas_ano: Sequence[float], sexo: str) -> np.ndarray:
    """Calcula e0 para uma ou várias séries de óbitos.

    ``obitos`` pode ser 1D (18 grupos) ou 2D (simulações x 18). Devolve um
    vetor com um e0 por série; ``nan`` onde a tábua não é calculável.
    """
    if sexo not in ("1", "2"):
        raise ValueError("sexo deve ser '1' (homens) ou '2' (mulheres).")
    d = np.atleast_2d(np.asarray(obitos, dtype=float))
    py = np.asarray(pessoas_ano, dtype=float)
    if d.shape[1] != NUM_GRUPOS or py.shape != (NUM_GRUPOS,):
        raise ValueError(f"São necessários {NUM_GRUPOS} grupos etários.")
    if np.any(py <= 0):
        return np.full(d.shape[0], np.nan)

    m = d / py
    n = np.array(GRUPOS_LARGURA[:-1], dtype=float)
    a = np.empty((d.shape[0], NUM_GRUPOS - 1))
    a[:, 0], a[:, 1] = _separacao_infantil(m[:, 0], sexo)
    a[:, 2:] = n[2:] / 2.0

    q = np.minimum(1.0, n * m[:, :-1] / (1.0 + (n - a) * m[:, :-1]))
    sobreviventes = np.ones((d.shape[0], NUM_GRUPOS))
    sobreviventes[:, 1:] = np.cumprod(1.0 - q, axis=1)

    anos_vividos = np.empty((d.shape[0], NUM_GRUPOS))
    saem = sobreviventes[:, :-1] - sobreviventes[:, 1:]
    anos_vividos[:, :-1] = n * sobreviventes[:, 1:] + a * saem
    with np.errstate(divide="ignore", invalid="ignore"):
        anos_vividos[:, -1] = np.where(m[:, -1] > 0, sobreviventes[:, -1] / m[:, -1], np.nan)
    return anos_vividos.sum(axis=1) / sobreviventes[:, 0]


def esperanca_vida_com_incerteza(
    obitos: Sequence[float],
    pessoas_ano: Sequence[float],
    sexo: str,
    *,
    simulacoes: int = 200,
    semente: int = 20261124,
) -> EstimativaE0 | None:
    """e0 pontual e intervalo de 95% por simulação de Poisson dos óbitos.

    Devolve ``None`` quando a tábua não pode ser calculada (por exemplo,
    pessoas-ano não positivas ou óbitos zerados na faixa aberta).
    """
    d = np.asarray(obitos, dtype=float)
    ponto = tabua_de_vida(d, pessoas_ano, sexo)[0]
    if not np.isfinite(ponto):
        return None
    gerador = np.random.default_rng(semente)
    sorteios = gerador.poisson(d, size=(simulacoes, NUM_GRUPOS))
    valores = tabua_de_vida(sorteios, pessoas_ano, sexo)
    validos = valores[np.isfinite(valores)]
    if validos.size < 20:
        return EstimativaE0(float(ponto), float("nan"), float("nan"), int(validos.size))
    inferior, superior = np.percentile(validos, [2.5, 97.5])
    return EstimativaE0(float(ponto), float(inferior), float(superior), int(validos.size))


FAIXAS_CONTRIBUICAO: dict[str, tuple[int, int]] = {
    "0 anos": (0, 1),
    "1-4 anos": (1, 2),
    "5-14 anos": (2, 4),
    "15-39 anos": (4, 8),
    "40-64 anos": (8, 13),
    "65 anos ou mais": (13, NUM_GRUPOS),
}


def contribuicao_por_faixa(
    obitos: Sequence[float],
    pessoas_ano: Sequence[float],
    sexo: str,
    *,
    simulacoes: int = 400,
    semente: int = 20261124,
) -> dict[str, float]:
    """Parcela da variância de e0 atribuível à aleatoriedade dos óbitos de cada faixa.

    Sorteia Poisson de uma faixa por vez, mantendo as outras no valor observado, e
    normaliza as variâncias para somarem 1. É uma decomposição de primeira ordem,
    suficiente para dizer onde está a maior parte da incerteza. Vazio se não calculável.
    """
    d = np.asarray(obitos, dtype=float)
    if not np.isfinite(tabua_de_vida(d, pessoas_ano, sexo)[0]):
        return {}
    gerador = np.random.default_rng(semente)
    variancias: dict[str, float] = {}
    for nome, (ini, fim) in FAIXAS_CONTRIBUICAO.items():
        sorteios = np.tile(d, (simulacoes, 1))
        sorteios[:, ini:fim] = gerador.poisson(d[ini:fim], size=(simulacoes, fim - ini))
        valores = tabua_de_vida(sorteios, pessoas_ano, sexo)
        validos = valores[np.isfinite(valores)]
        variancias[nome] = float(np.var(validos, ddof=1)) if validos.size > 2 else 0.0
    total = sum(variancias.values())
    if total <= 0:
        return {}
    return {nome: v / total for nome, v in variancias.items()}
