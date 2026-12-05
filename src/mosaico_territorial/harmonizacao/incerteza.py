"""Incerteza e sensibilidade da harmonização."""

from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd

from mosaico_territorial.harmonizacao.areal import pesos_por_populacao, transferir


def sensibilidade_entre_metodos(
    valores: pd.Series, pesos_por_metodo: dict[str, pd.DataFrame], *, tipo: str = "extensiva"
) -> pd.DataFrame:
    """Compara o resultado por alvo entre métodos: mínimo, máximo e amplitude relativa."""
    if len(pesos_por_metodo) < 2:
        raise ValueError("São necessários ao menos dois métodos para medir sensibilidade.")
    tabela = pd.DataFrame(
        {nome: transferir(valores, p, tipo=tipo) for nome, p in pesos_por_metodo.items()}
    )
    saida = pd.DataFrame({"minimo": tabela.min(axis=1), "maximo": tabela.max(axis=1)})
    media = tabela.mean(axis=1)
    saida["amplitude_relativa"] = (saida["maximo"] - saida["minimo"]) / media.where(media != 0)
    return saida


def incerteza_por_deslocamento(
    fonte: gpd.GeoDataFrame,
    alvo: gpd.GeoDataFrame,
    pontos: gpd.GeoDataFrame,
    coluna_populacao: str,
    valores: pd.Series,
    *,
    sigma: float,
    simulacoes: int = 200,
    semente: int = 20261205,
) -> pd.DataFrame:
    """Propaga erro de localização dos pontos (desvio ``sigma``, em metros) ao resultado.

    Cada simulação desloca os pontos com ruído gaussiano e refaz a harmonização; devolve
    média, desvio e intervalo de 95% por alvo.
    """
    if sigma < 0 or simulacoes < 2:
        raise ValueError("sigma deve ser >= 0 e simulacoes >= 2.")
    rng = np.random.default_rng(semente)
    xs, ys = pontos.geometry.x.to_numpy(), pontos.geometry.y.to_numpy()
    colunas = []
    for _ in range(simulacoes):
        mexidos = pontos.copy()
        mexidos.geometry = gpd.points_from_xy(
            xs + rng.normal(0, sigma, len(xs)), ys + rng.normal(0, sigma, len(ys)), crs=pontos.crs
        )
        pesos = pesos_por_populacao(fonte, alvo, mexidos, coluna_populacao)
        colunas.append(transferir(valores, pesos).reindex(alvo.index, fill_value=0.0))
    sims = pd.concat(colunas, axis=1)
    return pd.DataFrame(
        {
            "media": sims.mean(axis=1),
            "desvio": sims.std(axis=1, ddof=1),
            "inferior": sims.quantile(0.025, axis=1),
            "superior": sims.quantile(0.975, axis=1),
        }
    )
