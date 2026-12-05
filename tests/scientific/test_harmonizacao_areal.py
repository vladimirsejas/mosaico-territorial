"""Verdade conhecida: dados sintéticos em que a resposta correta é calculável à mão."""

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point, box

from mosaico_territorial.harmonizacao.areal import (
    conservacao,
    interseccoes,
    pesos_areais,
    pesos_por_populacao,
    transferir,
)

CRS = "EPSG:5880"


def gdf(geoms, **cols):
    return gpd.GeoDataFrame(cols, geometry=geoms, crs=CRS)


@pytest.fixture
def cenario():
    # fonte: dois quadrados 10x10 lado a lado; alvo: três faixas verticais de largura 20/3
    fonte = gdf([box(0, 0, 10, 10), box(10, 0, 20, 10)])
    alvo = gdf([box(0, 0, 5, 10), box(5, 0, 15, 10), box(15, 0, 20, 10)])
    return fonte, alvo


def test_pesos_somam_um_por_fonte(cenario):
    fonte, alvo = cenario
    pesos = pesos_areais(fonte, alvo)
    assert pesos.groupby("id_fonte")["peso"].sum().tolist() == pytest.approx([1.0, 1.0])
    p = pesos.set_index(["id_fonte", "id_alvo"])["peso"]
    assert p[(0, 0)] == pytest.approx(0.5) and p[(0, 1)] == pytest.approx(0.5)


def test_contagem_e_conservada_e_correta(cenario):
    fonte, alvo = cenario
    valores = pd.Series([100.0, 40.0], index=fonte.index)
    saida = transferir(valores, pesos_areais(fonte, alvo))
    assert saida.tolist() == pytest.approx([50.0, 70.0, 20.0])
    assert conservacao(valores, saida) < 1e-12


def test_taxa_intensiva_e_media_ponderada(cenario):
    fonte, alvo = cenario
    taxas = pd.Series([10.0, 20.0], index=fonte.index)
    saida = transferir(taxas, pesos_areais(fonte, alvo), tipo="intensiva")
    assert saida.tolist() == pytest.approx([10.0, 15.0, 20.0])
    with pytest.raises(ValueError):
        transferir(taxas, pesos_areais(fonte, alvo), tipo="outra")


def test_interseccoes_so_pecas_com_area(cenario):
    fonte, alvo = cenario
    assert len(interseccoes(fonte, alvo)) == 4


def test_populacao_concentrada_muda_o_resultado_areal(cenario):
    fonte, alvo = cenario
    # toda a população da fonte 0 mora na metade de x<5 (o alvo 0), apesar de a área ser dividida
    pts = gdf([Point(2, 5), Point(3, 5), Point(12, 5)], pop=[50, 50, 10])
    pesos = pesos_por_populacao(fonte, alvo, pts, "pop")
    valores = pd.Series([100.0, 40.0], index=fonte.index)
    saida = transferir(valores, pesos)
    assert saida.get(0) == pytest.approx(100.0)
    assert saida.get(1) == pytest.approx(40.0)
    assert conservacao(valores, saida) < 1e-12
    assert not pesos["recorreu_a_area"].any()


def test_fonte_sem_pontos_recorre_a_area_e_e_marcada(cenario):
    fonte, alvo = cenario
    pts = gdf([Point(2, 5)], pop=[10])
    pesos = pesos_por_populacao(fonte, alvo, pts, "pop")
    assert pesos.loc[pesos["id_fonte"] == 1, "recorreu_a_area"].all()
    valores = pd.Series([100.0, 40.0], index=fonte.index)
    assert conservacao(valores, transferir(valores, pesos)) < 1e-12
