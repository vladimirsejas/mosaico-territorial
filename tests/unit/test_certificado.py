from datetime import date

import pytest

from mosaico_territorial.contratos.certificado import CertEstabilidade, CertIncerteza
from mosaico_territorial.indicadores.esperanca_vida import calcular_esperanca_vida_ao_nascer
from mosaico_territorial.qualidade.certificado_e0 import (
    classificar_adequacao,
    emitir_certificado_e0,
)

PY = [20000, 80000] + [100000] * 15 + [40000]


def obitos(escala=1.0):
    base = [60, 40, 30, 30, 60, 90, 120, 160, 220, 300, 420, 600, 900, 1300, 1900, 2800, 4000, 7000]
    return [b * escala for b in base]


def resultado(d):
    return calcular_esperanca_vida_ao_nascer(
        d, PY, territorio_codigo="11001", nivel_geografico="microrregiao",
        periodo_inicio=date(2022, 1, 1), periodo_fim=date(2024, 12, 31), sexo="1",
        fontes=["teste"],
    )


def emitir(d):
    return emitir_certificado_e0(
        resultado(d), d, PY, entradas_sha256={"x.csv": "a" * 64}, commit_git="abc",
        malha_territorial="teste", reexecucao="python emitir.py",
    )


def test_certificado_basico_e_decomposicao_soma_um():
    c = emitir(obitos())
    assert c is not None and c.componentes_avaliados == ("incerteza", "completude", "privacidade")
    assert sum(c.incerteza.contribuicoes.values()) == pytest.approx(1.0)
    assert c.estabilidade.status == "nao_avaliada"
    assert c.incerteza.incerteza_padrao == pytest.approx(c.incerteza.semi_intervalo / 1.959964)


def test_mais_obitos_dao_mais_confianca():
    pouco = emitir(obitos(0.05))
    muito = emitir(obitos(1.0))
    assert muito.incerteza.semi_intervalo < pouco.incerteza.semi_intervalo
    assert "ABCD".index(muito.adequacao) <= "ABCD".index(pouco.adequacao)


def test_identificador_e_estavel_e_muda_com_o_conteudo():
    a, b = emitir(obitos()), emitir(obitos())
    assert a.identificador() == b.identificador()
    assert emitir(obitos(0.5)).identificador() != a.identificador()


def test_celula_pequena_e_suprimida_e_fonte_restrita_eleva_risco():
    d = obitos()
    d[1] = 3
    c = emitir(d)  # fonte_publica=False por padrao (fail-closed)
    assert c.privacidade.risco == "medio" and c.completude.menor_celula_suprimida
    assert c.completude.menor_celula_publicada is None
    assert 3.0 not in c.completude.model_dump().values()  # o valor 3 nao vaza no laudo


def test_fonte_publica_nao_eleva_risco_mas_ainda_suprime():
    d = obitos()
    d[1] = 3
    r = resultado(d)
    c = emitir_certificado_e0(r, d, PY, entradas_sha256={}, commit_git=None,
                              malha_territorial="t", reexecucao="r", fonte_publica=True)
    assert c.privacidade.risco == "baixo" and c.completude.menor_celula_suprimida


def test_adequacao_regras():
    assert classificar_adequacao(0.3, True) == "A"
    assert classificar_adequacao(0.9, True) == "B"
    assert classificar_adequacao(1.5, True) == "C"
    assert classificar_adequacao(5.0, True) == "D"
    assert classificar_adequacao(0.1, False) == "D"


def test_contratos_recusam_incoerencia():
    with pytest.raises(ValueError):
        CertEstabilidade(status="avaliada")
    with pytest.raises(ValueError):
        CertEstabilidade(status="nao_avaliada", indice=0.9)
    with pytest.raises(ValueError):
        CertIncerteza(incerteza_padrao=1, semi_intervalo=2, nivel_confianca=0.95,
                      metodo="m", contribuicoes={"a": 0.5})


def test_suprimido_nao_gera_certificado():
    d = obitos()
    r = calcular_esperanca_vida_ao_nascer(
        d, [0] + PY[1:], territorio_codigo="1", nivel_geografico="m",
        periodo_inicio=date(2022, 1, 1), periodo_fim=date(2022, 12, 31), sexo="1", fontes=["t"],
    )
    assert r.suprimido
    assert emitir_certificado_e0(r, d, PY, entradas_sha256={}, commit_git=None,
                                 malha_territorial="t", reexecucao="r") is None


def test_identificador_cientifico_ignora_commit_e_ambiente():
    d = obitos()
    a = emitir(d)
    b = a.model_copy(update={"proveniencia": a.proveniencia.model_copy(
        update={"commit_git": "outro", "ambiente": {"numpy": "9"}, "reexecucao": "x"})})
    assert a.identificador() != b.identificador()
    assert a.identificador_cientifico() == b.identificador_cientifico()
    c = emitir(obitos(0.5))
    assert a.identificador_cientifico() != c.identificador_cientifico()
