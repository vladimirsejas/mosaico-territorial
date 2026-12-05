import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point, box

from mosaico_territorial.harmonizacao.areal import (
    conservacao,
    pesos_areais,
    pesos_por_populacao,
    transferir,
)
from mosaico_territorial.harmonizacao.dasimetrica import pesos_dasimetricos
from mosaico_territorial.harmonizacao.incerteza import (
    incerteza_por_deslocamento,
    sensibilidade_entre_metodos,
)

CRS = "EPSG:5880"


def gdf(geoms, **cols):
    return gpd.GeoDataFrame(cols, geometry=geoms, crs=CRS)


@pytest.fixture
def cenario():
    fonte = gdf([box(0, 0, 10, 10), box(10, 0, 20, 10)])
    alvo = gdf([box(0, 0, 5, 10), box(5, 0, 15, 10), box(15, 0, 20, 10)])
    return fonte, alvo


def test_dasimetrica_concentra_na_area_habitavel(cenario):
    fonte, alvo = cenario
    mascara = gdf([box(0, 0, 4, 10), box(12, 0, 20, 10)])  # fonte 1 só habitável em x>=12
    pesos = pesos_dasimetricos(fonte, alvo, mascara)
    valores = pd.Series([100.0, 40.0], index=fonte.index)
    saida = transferir(valores, pesos)
    assert saida.get(0) == pytest.approx(100.0)  # fonte 0 habitável só em x<4, dentro do alvo 0
    assert saida.get(1) == pytest.approx(40 * 3 / 8)  # habitável 12..15 de 12..20
    assert conservacao(valores, saida) < 1e-12


def test_dasimetrica_sem_area_habitavel_recorre_e_marca(cenario):
    fonte, alvo = cenario
    pesos = pesos_dasimetricos(fonte, alvo, gdf([box(0, 0, 4, 10)]))
    assert pesos.loc[pesos["id_fonte"] == 1, "recorreu_a_area"].all()
    assert not pesos.loc[pesos["id_fonte"] == 0, "recorreu_a_area"].any()


def test_sensibilidade_entre_metodos(cenario):
    fonte, alvo = cenario
    pts = gdf([Point(2, 5), Point(3, 5), Point(12, 5)], pop=[50, 50, 10])
    valores = pd.Series([100.0, 40.0], index=fonte.index)
    s = sensibilidade_entre_metodos(
        valores,
        {"area": pesos_areais(fonte, alvo), "pop": pesos_por_populacao(fonte, alvo, pts, "pop")},
    )
    assert s.loc[0, "amplitude_relativa"] == pytest.approx((100 - 50) / 75)
    with pytest.raises(ValueError):
        sensibilidade_entre_metodos(valores, {"area": pesos_areais(fonte, alvo)})


def test_incerteza_zero_sem_ruido_e_cresce_com_ruido(cenario):
    fonte, alvo = cenario
    pts = gdf([Point(4.9, 5), Point(2, 5), Point(12, 5)], pop=[50, 50, 10])
    valores = pd.Series([100.0, 40.0], index=fonte.index)
    zero = incerteza_por_deslocamento(fonte, alvo, pts, "pop", valores, sigma=0.0, simulacoes=5)
    assert zero["desvio"].max() == pytest.approx(0.0)
    ruido = incerteza_por_deslocamento(fonte, alvo, pts, "pop", valores, sigma=1.0, simulacoes=60)
    assert ruido.loc[0, "desvio"] > 0
    repetido = incerteza_por_deslocamento(
        fonte, alvo, pts, "pop", valores, sigma=1.0, simulacoes=60
    )
    pd.testing.assert_frame_equal(ruido, repetido)
