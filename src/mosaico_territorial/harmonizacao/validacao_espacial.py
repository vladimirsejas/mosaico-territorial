"""Verificações espaciais entre duas camadas (fonte e alvo) antes de harmonizar."""

from __future__ import annotations

from dataclasses import dataclass

import geopandas as gpd


@dataclass(frozen=True)
class CoberturaEspacial:
    """Quanto da fonte cai dentro do alvo e vice-versa (fração da área, 0 a 1)."""

    area_fonte: float
    area_alvo: float
    area_comum: float

    @property
    def fonte_coberta(self) -> float:
        return self.area_comum / self.area_fonte if self.area_fonte else 0.0

    @property
    def alvo_coberto(self) -> float:
        return self.area_comum / self.area_alvo if self.area_alvo else 0.0


def exigir_mesmo_crs(fonte: gpd.GeoDataFrame, alvo: gpd.GeoDataFrame) -> None:
    if fonte.crs is None or alvo.crs is None:
        raise ValueError("Ambas as camadas precisam declarar CRS.")
    if fonte.crs != alvo.crs:
        raise ValueError(f"CRS diferentes: {fonte.crs} e {alvo.crs}. Reprojete antes.")


def sobreposicoes_internas(camada: gpd.GeoDataFrame, tolerancia_area: float = 1e-6) -> float:
    """Área total de sobreposição entre unidades da mesma camada (deveria ser ~0)."""
    geoms = list(camada.geometry)
    indice = camada.sindex
    total = 0.0
    for i, g in enumerate(geoms):
        for j in indice.query(g, predicate="intersects"):
            if j > i:
                a = g.intersection(geoms[j]).area
                if a > tolerancia_area:
                    total += a
    return total


def cobertura(fonte: gpd.GeoDataFrame, alvo: gpd.GeoDataFrame) -> CoberturaEspacial:
    """Mede a área comum entre as camadas (devem estar no mesmo CRS métrico)."""
    exigir_mesmo_crs(fonte, alvo)
    f, a = fonte[[fonte.geometry.name]], alvo[[alvo.geometry.name]]
    comum = gpd.overlay(f, a, how="intersection")
    return CoberturaEspacial(
        area_fonte=float(fonte.area.sum()),
        area_alvo=float(alvo.area.sum()),
        area_comum=float(comum.area.sum()),
    )
