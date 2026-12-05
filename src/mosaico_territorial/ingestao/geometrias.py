"""Leitura e validação de geometrias territoriais (polígonos de setores, municípios etc.).

Regras: a leitura nunca "conserta" geometria em silêncio. Problemas viram um relatório
explícito; o reparo, quando pedido, é registrado em cada linha alterada.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import geopandas as gpd
import shapely
from shapely.validation import explain_validity

TIPOS_POLIGONAIS = {"Polygon", "MultiPolygon"}


@dataclass(frozen=True)
class RelatorioGeometrias:
    """Resumo da qualidade de uma camada de polígonos."""

    total: int
    nulas: int
    vazias: int
    invalidas: int
    nao_poligonais: int
    crs: str | None
    duplicados_codigo: int
    motivos_invalidas: dict[int, str] = field(default_factory=dict)

    @property
    def utilizavel(self) -> bool:
        return (
            self.total > 0
            and self.crs is not None
            and self.nulas == 0
            and self.vazias == 0
            and self.invalidas == 0
            and self.nao_poligonais == 0
            and self.duplicados_codigo == 0
        )


def ler_camada(caminho: str | Path, *, coluna_codigo: str | None = None) -> gpd.GeoDataFrame:
    """Lê GeoJSON/GPKG/Shapefile. Se ``coluna_codigo`` for dada, ela é lida como texto."""
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"Camada não encontrada: {caminho}")
    camada = gpd.read_file(caminho)
    if coluna_codigo:
        if coluna_codigo not in camada.columns:
            raise KeyError(f"Coluna de código ausente na camada: {coluna_codigo}")
        camada[coluna_codigo] = camada[coluna_codigo].astype("string").str.strip()
    return camada


def diagnosticar(
    camada: gpd.GeoDataFrame, *, coluna_codigo: str | None = None
) -> RelatorioGeometrias:
    """Produz o relatório de qualidade sem alterar a camada."""
    geom = camada.geometry
    nulas = int(geom.isna().sum())
    presentes = geom[~geom.isna()]
    vazias = int(presentes.is_empty.sum())
    validas_mascara = presentes.is_valid
    motivos = {
        int(i): explain_validity(g)
        for i, g in presentes[~validas_mascara].items()
        if not g.is_empty
    }
    nao_poligonais = int((~presentes.geom_type.isin(TIPOS_POLIGONAIS) & ~presentes.is_empty).sum())
    duplicados = 0
    if coluna_codigo and coluna_codigo in camada.columns:
        duplicados = int(camada[coluna_codigo].duplicated(keep=False).sum())
    return RelatorioGeometrias(
        total=len(camada),
        nulas=nulas,
        vazias=vazias,
        invalidas=len(motivos),
        nao_poligonais=nao_poligonais,
        crs=camada.crs.to_string() if camada.crs is not None else None,
        duplicados_codigo=duplicados,
        motivos_invalidas=motivos,
    )


def reparar(camada: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Repara geometrias inválidas (make_valid), marcando-as em ``geometria_reparada``."""
    saida = camada.copy()
    invalida = ~saida.geometry.isna() & ~saida.geometry.is_valid
    saida["geometria_reparada"] = invalida
    if invalida.any():
        reparadas = shapely.make_valid(saida.loc[invalida, saida.geometry.name].values)
        saida.loc[invalida, saida.geometry.name] = list(reparadas)
        saida = saida.set_geometry(saida.geometry.name)
    return saida


def projetar_para_area(
    camada: gpd.GeoDataFrame, crs_metrico: str = "EPSG:5880"
) -> gpd.GeoDataFrame:
    """Projeta para um CRS métrico de área (padrão: SIRGAS 2000 / Brazil Polyconic).

    Interseções e áreas só devem ser calculadas em CRS métrico, nunca em graus.
    """
    if camada.crs is None:
        raise ValueError("A camada não declara CRS; defina-o explicitamente antes de projetar.")
    return camada.to_crs(crs_metrico)
