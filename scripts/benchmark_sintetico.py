"""Benchmark de harmonização com verdade sintética conhecida.

Gera um mundo de indivíduos com concentração urbana, agrega em zonas-fonte, transfere para
zonas-alvo diferentes e compara com a contagem verdadeira por alvo. Compara: peso areal
(mosaico-territorial), area_interpolate do tobler, peso por população auxiliar (amostra
ruidosa dos pontos, como o CNEFE) e dasimétrico (máscara de áreas habitadas).

Uso: python scripts/benchmark_sintetico.py PASTA_SAIDA [REPLICAS]
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import MultiPoint, Point, box
from shapely.ops import voronoi_diagram

from mosaico_territorial.harmonizacao.areal import pesos_areais, pesos_por_populacao, transferir
from mosaico_territorial.harmonizacao.dasimetrica import pesos_dasimetricos

LADO = 20_000.0
CRS = "EPSG:5880"


def _zonas(rng, n: int) -> gpd.GeoDataFrame:
    envelope = box(0, 0, LADO, LADO)
    sementes = MultiPoint(rng.uniform(0, LADO, size=(n, 2)))
    celulas = [c.intersection(envelope) for c in voronoi_diagram(sementes, envelope=envelope).geoms]
    return gpd.GeoDataFrame(geometry=celulas, crs=CRS).reset_index(drop=True)


def _mundo(rng, n_pessoas: int, concentracao: float) -> gpd.GeoDataFrame:
    n_urb = int(n_pessoas * concentracao)
    nucleos = rng.uniform(0.15 * LADO, 0.85 * LADO, size=(4, 2))
    urb = np.vstack([rng.normal(c, 900.0, size=(n_urb // 4, 2)) for c in nucleos]).clip(0, LADO)
    rural = rng.uniform(0, LADO, size=(n_pessoas - len(urb), 2))
    xy = np.vstack([urb, rural])
    return gpd.GeoDataFrame(geometry=[Point(p) for p in xy], crs=CRS)


def _contar(pontos: gpd.GeoDataFrame, zonas: gpd.GeoDataFrame) -> pd.Series:
    j = gpd.sjoin(pontos, zonas[["geometry"]], how="inner", predicate="within")
    return j.groupby("index_right").size().reindex(zonas.index, fill_value=0).astype(float)


def _erro(estimado: pd.Series, verdade: pd.Series) -> dict:
    est = estimado.reindex(verdade.index).fillna(0.0)
    return {
        "wape": float((est - verdade).abs().sum() / verdade.sum()),
        "conservacao": float(abs(est.sum() - verdade.sum()) / verdade.sum()),
    }


def uma_replica(semente: int, concentracao: float) -> list[dict]:
    rng = np.random.default_rng(semente)
    mundo = _mundo(rng, 20_000, concentracao)
    fonte, alvo = _zonas(rng, 30), _zonas(rng, 60)
    fonte["pop"] = _contar(mundo, fonte)
    verdade = _contar(mundo, alvo)
    # auxiliar: amostra de 30% dos pontos, deslocada ~150 m (como endereços aproximados)
    amostra = mundo.sample(frac=0.30, random_state=semente).copy()
    desloc = rng.normal(0, 150.0, size=(len(amostra), 2))
    amostra["geometry"] = [
        Point(p.x + dx, p.y + dy) for p, (dx, dy) in zip(amostra.geometry, desloc, strict=True)
    ]
    amostra["n"] = 1.0
    mascara = gpd.GeoDataFrame(geometry=[amostra.buffer(250).union_all()], crs=CRS)

    saidas = {}
    saidas["areal"] = transferir(fonte["pop"], pesos_areais(fonte, alvo))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from tobler.area_weighted import area_interpolate

        tob = area_interpolate(
            fonte[["pop", "geometry"]], alvo[["geometry"]], extensive_variables=["pop"]
        )
    saidas["tobler_areal"] = tob["pop"]
    saidas["populacao_auxiliar"] = transferir(
        fonte["pop"], pesos_por_populacao(fonte, alvo, amostra, "n")
    )
    saidas["dasimetrico"] = transferir(fonte["pop"], pesos_dasimetricos(fonte, alvo, mascara))
    linhas = []
    for metodo, est in saidas.items():
        linhas.append(
            {
                "semente": semente,
                "concentracao": concentracao,
                "metodo": metodo,
                **_erro(est, verdade),
            }
        )
    return linhas


def main() -> int:
    saida = Path(sys.argv[1])
    saida.mkdir(parents=True, exist_ok=True)
    replicas = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    linhas = []
    for conc in (0.0, 0.5, 0.8):
        for s in range(replicas):
            linhas += uma_replica(1000 + s, conc)
    df = pd.DataFrame(linhas)
    df.to_csv(saida / "benchmark_sintetico.csv", index=False)
    resumo = df.groupby(["concentracao", "metodo"])[["wape", "conservacao"]].agg(["median", "max"])
    print(resumo.round(4).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
