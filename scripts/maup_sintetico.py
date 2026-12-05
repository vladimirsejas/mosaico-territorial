"""Sensibilidade ao recorte (MAUP) com verdade sintética.

Mundo com risco que varia no espaço. Para cada escala (número de zonas) sorteia várias
partições; para pontos de teste fixos compara a taxa da zona que contém o ponto em cada
partição. A dispersão entre partições (MAUP) é comparada à dispersão esperada só pelo acaso
de Poisson (a incerteza que o certificado já mede).

Uso: python scripts/maup_sintetico.py PASTA_SAIDA [PARTICOES]
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import MultiPoint, Point, box
from shapely.ops import voronoi_diagram

LADO = 20_000.0
CRS = "EPSG:5880"


def _zonas(rng, n):
    env = box(0, 0, LADO, LADO)
    sem = MultiPoint(rng.uniform(0, LADO, size=(n, 2)))
    cel = [c.intersection(env) for c in voronoi_diagram(sem, envelope=env).geoms]
    return gpd.GeoDataFrame(geometry=cel, crs=CRS)


def _risco(x, y):
    # gradiente leste-oeste mais dois focos locais
    base = 0.01 + 0.02 * (x / LADO)
    foco = 0.04 * np.exp(-(((x - 6000) ** 2 + (y - 7000) ** 2) / (2 * 1500**2)))
    foco += 0.03 * np.exp(-(((x - 15000) ** 2 + (y - 14000) ** 2) / (2 * 1200**2)))
    return base + foco


def main() -> int:
    saida = Path(sys.argv[1])
    saida.mkdir(parents=True, exist_ok=True)
    particoes = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    rng = np.random.default_rng(20261205)
    n = 40_000
    xy = np.column_stack([rng.uniform(0, LADO, n), rng.normal(LADO / 2, 4500, n).clip(0, LADO)])
    evento = rng.random(n) < _risco(xy[:, 0], xy[:, 1])
    pessoas = gpd.GeoDataFrame(
        {"evento": evento.astype(float)}, geometry=[Point(p) for p in xy], crs=CRS
    )
    teste = rng.uniform(2000, LADO - 2000, size=(150, 2))
    teste_gdf = gpd.GeoDataFrame(geometry=[Point(p) for p in teste], crs=CRS)
    linhas = []
    for escala in (10, 25, 50, 100, 200, 400):
        taxas = np.full((particoes, len(teste)), np.nan)
        esperado = np.full((particoes, len(teste)), np.nan)
        for k in range(particoes):
            z = _zonas(rng, escala)
            j = gpd.sjoin(pessoas, z, how="inner", predicate="within")
            ev = j.groupby("index_right")["evento"].agg(["sum", "count"])
            taxa = (ev["sum"] / ev["count"]).reindex(z.index)
            dp_poisson = np.sqrt(taxa * (1 - taxa) / ev["count"].reindex(z.index))
            t = gpd.sjoin(teste_gdf, z, how="left", predicate="within")["index_right"]
            t = t[~t.index.duplicated()].reindex(teste_gdf.index)
            taxas[k] = taxa.reindex(t.values).values
            esperado[k] = dp_poisson.reindex(t.values).values
        dp_maup = np.nanstd(taxas, axis=0, ddof=1)
        dp_acaso = np.nanmean(esperado, axis=0)
        razao = dp_maup / dp_acaso
        linhas.append(
            {
                "zonas": escala,
                "dp_entre_particoes": float(np.nanmedian(dp_maup)),
                "dp_acaso_poisson": float(np.nanmedian(dp_acaso)),
                "razao_maup_sobre_acaso": float(np.nanmedian(razao)),
                "pontos_com_razao_maior_que_1": float(np.nanmean(razao > 1)),
            }
        )
    df = pd.DataFrame(linhas)
    df.to_csv(saida / "maup_sintetico.csv", index=False)
    print(df.round(5).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
