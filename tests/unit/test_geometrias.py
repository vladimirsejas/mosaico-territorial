import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Polygon, box

from mosaico_territorial.harmonizacao.validacao_espacial import (
    cobertura,
    exigir_mesmo_crs,
    sobreposicoes_internas,
)
from mosaico_territorial.ingestao.geometrias import (
    diagnosticar,
    ler_camada,
    projetar_para_area,
    reparar,
)
from mosaico_territorial.normalizacao.territorios import (
    tabela_para_territorios,
    verificar_hierarquia,
)


def camada(geoms, codigos=None, crs="EPSG:5880"):
    codigos = codigos or [f"0{i}" for i in range(len(geoms))]
    return gpd.GeoDataFrame({"cod": codigos}, geometry=geoms, crs=crs)


def test_diagnostico_camada_boa():
    r = diagnosticar(camada([box(0, 0, 1, 1), box(1, 0, 2, 1)]), coluna_codigo="cod")
    assert r.utilizavel and r.invalidas == 0


def test_diagnostico_e_reparo_de_gravata_borboleta():
    gravata = Polygon([(0, 0), (2, 2), (2, 0), (0, 2)])
    c = camada([gravata, box(5, 5, 6, 6)])
    r = diagnosticar(c)
    assert r.invalidas == 1 and not r.utilizavel
    ok = reparar(c)
    assert list(ok["geometria_reparada"]) == [True, False]
    assert ok.geometry.is_valid.all()
    assert diagnosticar(ok).invalidas == 0


def test_diagnostico_detecta_codigo_duplicado_nulo_e_sem_crs():
    c = camada([box(0, 0, 1, 1), None], codigos=["a", "a"], crs=None)
    r = diagnosticar(c, coluna_codigo="cod")
    assert r.nulas == 1 and r.duplicados_codigo == 2 and r.crs is None


def test_ler_camada_preserva_zeros(tmp_path):
    geoms = [box(0, 0, 1, 1), box(1, 0, 2, 1)]
    c = gpd.GeoDataFrame({"cod": ["0012", "3543907"]}, geometry=geoms, crs="EPSG:4326")
    arq = tmp_path / "c.geojson"
    c.to_file(arq, driver="GeoJSON")
    lida = ler_camada(arq, coluna_codigo="cod")
    assert list(lida["cod"]) == ["0012", "3543907"]
    with pytest.raises(FileNotFoundError):
        ler_camada(tmp_path / "nao.geojson")


def test_projetar_exige_crs():
    with pytest.raises(ValueError):
        projetar_para_area(camada([box(0, 0, 1, 1)], crs=None))
    p = projetar_para_area(camada([box(-47.6, -22.4, -47.5, -22.3)], crs="EPSG:4326"))
    assert p.crs.to_epsg() == 5880 and p.area.iloc[0] > 1e7


def test_cobertura_e_sobreposicao():
    fonte = camada([box(0, 0, 10, 10)])
    alvo = camada([box(0, 0, 5, 10), box(5, 0, 15, 10)])
    cob = cobertura(fonte, alvo)
    assert cob.fonte_coberta == pytest.approx(1.0)
    assert cob.alvo_coberto == pytest.approx(100 / 150)
    assert sobreposicoes_internas(alvo) == pytest.approx(0.0)
    assert sobreposicoes_internas(camada([box(0, 0, 2, 2), box(1, 0, 3, 2)])) == pytest.approx(2.0)
    with pytest.raises(ValueError):
        exigir_mesmo_crs(fonte, camada([box(0, 0, 1, 1)], crs="EPSG:4326"))


def test_territorios_e_hierarquia():
    t = pd.DataFrame({"c": [3543907, 3550308], "n": ["Rio Claro", "São Paulo"], "p": ["35", "35"]})
    ts = tabela_para_territorios(t, coluna_codigo="c", coluna_nome="n", nivel="municipio",
                                 coluna_pai="p", tamanho_codigo=7)
    assert ts[0].codigo == "3543907" and ts[0].codigo_pai == "35"
    assert verificar_hierarquia(ts, []) == ["3543907", "3550308"]
    dup = pd.concat([t, t])
    with pytest.raises(ValueError):
        tabela_para_territorios(dup, coluna_codigo="c", coluna_nome="n", nivel="municipio")
