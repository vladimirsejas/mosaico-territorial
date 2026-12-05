import pandas as pd
import pytest

from mosaico_territorial.qualidade.certificado_e0 import classificar_adequacao
from mosaico_territorial.qualidade.estabilidade_territorial import estabilidade_da_unidade


def sub(e0s, semi=1.0, pa=1000.0):
    return pd.DataFrame({
        "e0": e0s,
        "e0_ic_inf": [e - semi for e in e0s],
        "e0_ic_sup": [e + semi for e in e0s],
        "pessoas_ano": [pa] * len(e0s),
    })


def test_subunidades_iguais_dao_estabilidade_maxima():
    r = estabilidade_da_unidade(sub([75, 75.1, 74.9, 75]), 4000)
    assert r.status == "avaliada" and r.indice == pytest.approx(1.0)


def test_heterogeneidade_real_derruba_indice():
    r = estabilidade_da_unidade(sub([65, 75, 80, 70, 85], semi=0.5), 5000)
    assert r.indice < 0.1
    assert r.metricas["i2"] > 0.9


def test_poucas_subunidades_ou_cobertura_baixa_nao_avalia():
    assert estabilidade_da_unidade(sub([75, 76]), 2000).status == "nao_avaliada"
    r = estabilidade_da_unidade(sub([75, 76, 77]), 100000)  # cobre 3% da populacao
    assert r.status == "nao_avaliada" and r.indice is None


def test_dominancia_e_leave_one_out():
    d = sub([75, 75, 75, 60], semi=0.5)
    d["pessoas_ano"] = [100, 100, 100, 10000]
    r = estabilidade_da_unidade(d, 10300)
    assert r.metricas["maior_parcela_populacao"] > 0.9
    assert r.metricas["desvio_leave_one_out_max_anos"] > 10


def test_estabilidade_baixa_rebaixa_um_nivel():
    assert classificar_adequacao(0.3, True, 0.4) == "A"
    assert classificar_adequacao(0.3, True, 1.5) == "B"
    assert classificar_adequacao(5.0, True, 1.5) == "D"
    assert classificar_adequacao(0.3, True, None) == "A"


def test_nota_aponta_municipio_mais_influente():
    d = sub([75, 75, 75, 60], semi=0.5)
    d["pessoas_ano"] = [100, 100, 100, 10000]
    d["codigo"] = ["a", "b", "c", "grande"]
    assert "grande" in estabilidade_da_unidade(d, 10300).nota
