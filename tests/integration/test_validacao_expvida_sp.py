"""Comparação de integração com valores agregados publicados pelo EXPVIDA."""

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest

from mosaico_territorial.indicadores import calcular_esperanca_vida_ao_nascer
from mosaico_territorial.motores import GRUPOS_INICIO as INICIO

PASTA = Path(__file__).parent.parent
ENTRADAS = PASTA / "fixtures" / "expvida_sp_2022_2024.csv"
REFERENCIA = PASTA / "fixtures" / "expvida_sp_2022_2024_referencia.csv"
TOLERANCIA = 5.1e-5


def carregar_dados():
    obitos = defaultdict(dict)
    pessoas_ano = defaultdict(dict)
    with ENTRADAS.open(encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo, delimiter=";"):
            sexo = linha["sexo"]
            idade = int(linha["idade_inicio"])
            obitos[sexo][idade] = float(linha["obitos"])
            pessoas_ano[sexo][idade] = float(linha["pessoas_ano"])
    return {
        sexo: (
            [obitos[sexo][idade] for idade in INICIO],
            [pessoas_ano[sexo][idade] for idade in INICIO],
        )
        for sexo in ("1", "2")
    }


def carregar_referencias():
    with REFERENCIA.open(encoding="utf-8", newline="") as arquivo:
        return {linha["sexo"]: linha for linha in csv.DictReader(arquivo, delimiter=";")}


@pytest.mark.parametrize("sexo", ["1", "2"])
def test_e0_sp_2022_2024_reproduz_valor_publicado_pelo_expvida(sexo):
    dados = carregar_dados()
    referencias = carregar_referencias()
    obitos, pessoas_ano = dados[sexo]

    resultado = calcular_esperanca_vida_ao_nascer(
        obitos,
        pessoas_ano,
        territorio_codigo="35",
        nivel_geografico="uf",
        periodo_inicio=date(2022, 1, 1),
        periodo_fim=date(2024, 12, 31),
        sexo=sexo,
        fontes=("EXPVIDA:agregados SIM/POPSVS",),
    )

    esperado = float(referencias[sexo]["e0"])
    assert resultado.suprimido is False
    assert resultado.natureza == "estimado"
    assert resultado.valor == pytest.approx(esperado, abs=TOLERANCIA)
    assert resultado.limite_inferior <= resultado.valor <= resultado.limite_superior
    assert "motor-sobrevivencia" in resultado.versao_metodo


def test_pessoas_ano_zero_suprime_resultado_sem_inventar_valor():
    dados = carregar_dados()
    obitos, pessoas_ano = dados["1"]
    pessoas_ano[0] = 0.0

    resultado = calcular_esperanca_vida_ao_nascer(
        obitos,
        pessoas_ano,
        territorio_codigo="35",
        nivel_geografico="uf",
        periodo_inicio=date(2022, 1, 1),
        periodo_fim=date(2024, 12, 31),
        sexo="1",
        fontes=("EXPVIDA:agregados SIM/POPSVS",),
    )

    assert resultado.suprimido is True
    assert resultado.valor is None
    assert resultado.motivo_supressao


def test_manifesto_registra_entradas_saida_versoes_e_commit(tmp_path):
    from mosaico_territorial.contratos import Execucao
    from mosaico_territorial.procedencia import criar_manifesto_execucao

    dados = carregar_dados()
    obitos, pessoas_ano = dados["1"]
    resultado = calcular_esperanca_vida_ao_nascer(
        obitos,
        pessoas_ano,
        territorio_codigo="35",
        nivel_geografico="uf",
        periodo_inicio=date(2022, 1, 1),
        periodo_fim=date(2024, 12, 31),
        sexo="1",
        fontes=("EXPVIDA:agregados SIM/POPSVS",),
    )
    arquivo_saida = tmp_path / "resultado.json"
    arquivo_saida.write_text(resultado.model_dump_json(), encoding="utf-8")
    execucao = Execucao(
        versao_software="0.1.0",
        parametros={
            "indicador": "esperanca_vida_ao_nascer",
            "territorio": "35",
            "periodo": "2022-2024",
            "sexo": "1",
            "simulacoes": 200,
            "semente": 20261124,
        },
        status="concluida",
    )

    manifesto = criar_manifesto_execucao(
        execucao,
        entradas=(ENTRADAS, REFERENCIA),
        saidas=(arquivo_saida,),
        pasta_git=Path(__file__).resolve().parents[2],
    )

    assert len(manifesto.entradas) == 2
    assert len(manifesto.saidas) == 1
    assert manifesto.saidas[0].sha256
    assert manifesto.commit_git
    assert "mosaico-sus" not in manifesto.dependencias
    assert manifesto.execucao.parametros["territorio"] == "35"
