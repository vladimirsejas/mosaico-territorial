"""Interpolação dasimétrica: a área só conta onde há gente morando (máscara habitável)."""

from __future__ import annotations

import geopandas as gpd
import pandas as pd

from mosaico_territorial.harmonizacao.areal import pesos_areais
from mosaico_territorial.harmonizacao.validacao_espacial import exigir_mesmo_crs


def pesos_dasimetricos(
    fonte: gpd.GeoDataFrame, alvo: gpd.GeoDataFrame, mascara: gpd.GeoDataFrame
) -> pd.DataFrame:
    """Pesos areais calculados só sobre a parte habitável de cada fonte.

    Fontes sem nenhuma área habitável recorrem à área total e ficam marcadas em
    ``recorreu_a_area``.
    """
    exigir_mesmo_crs(fonte, mascara)
    exigir_mesmo_crs(fonte, alvo)
    uniao = mascara.geometry.union_all()
    restrita = fonte.copy()
    restrita[restrita.geometry.name] = fonte.geometry.intersection(uniao)
    vazia = restrita.geometry.is_empty | restrita.geometry.isna()
    saidas = []
    if (~vazia).any():
        habitavel = pesos_areais(restrita.loc[~vazia], alvo)
        habitavel["recorreu_a_area"] = False
        saidas.append(habitavel)
    if vazia.any():
        total = pesos_areais(fonte.loc[vazia], alvo)
        total["recorreu_a_area"] = True
        saidas.append(total)
    return pd.concat(saidas, ignore_index=True)
