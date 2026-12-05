"""Interpolação areal e por população: transfere totais de zonas-fonte para zonas-alvo.

Para contagens (extensivas) o total é conservado: a soma no alvo é igual à soma na fonte,
desde que toda a fonte caia dentro do alvo. A conservação é verificada, não presumida.
"""

from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd

from mosaico_territorial.harmonizacao.validacao_espacial import exigir_mesmo_crs

_ID_F, _ID_A = "__id_fonte", "__id_alvo"


def interseccoes(fonte: gpd.GeoDataFrame, alvo: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Peças de interseção fonte x alvo, com a área de cada peça (CRS métrico obrigatório)."""
    exigir_mesmo_crs(fonte, alvo)
    f = fonte[[fonte.geometry.name]].copy()
    a = alvo[[alvo.geometry.name]].copy()
    f[_ID_F], a[_ID_A] = f.index, a.index
    pecas = gpd.overlay(f, a, how="intersection", keep_geom_type=True)
    pecas["area"] = pecas.area
    return pecas[pecas["area"] > 0].reset_index(drop=True)


def pesos_areais(fonte: gpd.GeoDataFrame, alvo: gpd.GeoDataFrame) -> pd.DataFrame:
    """Fração da área de cada fonte que cai em cada alvo (linhas somam 1 se coberta)."""
    pecas = interseccoes(fonte, alvo)
    area_fonte = fonte.area
    pecas["peso"] = pecas["area"] / pecas[_ID_F].map(area_fonte)
    return pecas[[_ID_F, _ID_A, "area", "peso"]].rename(
        columns={_ID_F: "id_fonte", _ID_A: "id_alvo"}
    )


def pesos_por_populacao(
    fonte: gpd.GeoDataFrame,
    alvo: gpd.GeoDataFrame,
    pontos_populacao: gpd.GeoDataFrame,
    coluna_populacao: str,
) -> pd.DataFrame:
    """Peso = parcela da população da fonte (dada por pontos, ex. CNEFE) que cai em cada alvo.

    Fontes sem nenhum ponto de população recorrem ao peso areal e são marcadas em
    ``recorreu_a_area``.
    """
    exigir_mesmo_crs(fonte, pontos_populacao)
    exigir_mesmo_crs(alvo, pontos_populacao)
    pts = pontos_populacao[[coluna_populacao, pontos_populacao.geometry.name]]
    na_fonte = gpd.sjoin(pts, fonte[[fonte.geometry.name]], how="inner", predicate="within")
    na_fonte = na_fonte.rename(columns={"index_right": "id_fonte"})
    com_alvo = gpd.sjoin(
        na_fonte[[coluna_populacao, "id_fonte", na_fonte.geometry.name]],
        alvo[[alvo.geometry.name]],
        how="inner",
        predicate="within",
    ).rename(columns={"index_right": "id_alvo"})
    soma = com_alvo.groupby(["id_fonte", "id_alvo"])[coluna_populacao].sum().rename("pop")
    pesos = soma.reset_index()
    pesos["peso"] = pesos["pop"] / pesos.groupby("id_fonte")["pop"].transform("sum")
    pesos["recorreu_a_area"] = False
    sem_pop = fonte.index.difference(pesos["id_fonte"].unique())
    if len(sem_pop):
        areal = pesos_areais(fonte.loc[sem_pop], alvo)
        areal["pop"] = np.nan
        areal["recorreu_a_area"] = True
        pesos = pd.concat([pesos, areal[["id_fonte", "id_alvo", "pop", "peso", "recorreu_a_area"]]])
    return pesos.reset_index(drop=True)


def transferir(valores: pd.Series, pesos: pd.DataFrame, *, tipo: str = "extensiva") -> pd.Series:
    """Aplica pesos a valores indexados pela fonte e devolve valores por alvo.

    ``extensiva`` (contagens): soma valor*peso. ``intensiva`` (taxas, médias): média
    ponderada pelos pesos, normalizada para somar 1 por alvo.
    """
    if tipo not in {"extensiva", "intensiva"}:
        raise ValueError("tipo deve ser 'extensiva' ou 'intensiva'.")
    p = pesos[pesos["id_fonte"].isin(valores.index)].copy()
    p["v"] = p["id_fonte"].map(valores)
    if tipo == "extensiva":
        return (p["v"] * p["peso"]).groupby(p["id_alvo"]).sum()
    p["w"] = p["peso"]
    num = (p["v"] * p["w"]).groupby(p["id_alvo"]).sum()
    den = p["w"].groupby(p["id_alvo"]).sum()
    return num / den


def conservacao(valores: pd.Series, transferido: pd.Series) -> float:
    """Diferença relativa entre o total da fonte e o do alvo (0 = conservação perfeita)."""
    total = float(valores.sum())
    return abs(float(transferido.sum()) - total) / total if total else 0.0
