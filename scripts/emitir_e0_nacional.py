"""Emite o e0 de todas as microrregiões com o Certificado Territorial de cada resultado.

Uso: python scripts/emitir_e0_nacional.py PASTA_EXPVIDA PASTA_SAIDA [PERIODO]

Lê BRASIL_taxas_por_idade.csv, BRASIL_municipios.csv e MUNICIPIO_MICRORREGIAO.csv; grava
resultados.jsonl, certificados.jsonl, certificados_dqv_prov.jsonl (JSON-LD) e resumo.csv.
Padrão de período: 2022-2024.
A estabilidade territorial usa os municípios de cada microrregião. Nada é gravado na
pasta de entrada.
"""

import json
import platform
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from mosaico_territorial.indicadores.esperanca_vida import calcular_esperanca_vida_ao_nascer
from mosaico_territorial.motores import GRUPOS_INICIO
from mosaico_territorial.procedencia.execucao import commit_git_atual, versoes_dependencias
from mosaico_territorial.procedencia.manifesto import calcular_sha256
from mosaico_territorial.qualidade.certificado_e0 import emitir_certificado_e0
from mosaico_territorial.qualidade.estabilidade_territorial import estabilidade_da_unidade
from mosaico_territorial.qualidade.jsonld import certificado_para_jsonld

ARQUIVO = "BRASIL_taxas_por_idade.csv"
MUNICIPIOS = "BRASIL_municipios.csv"
MAPA = "MUNICIPIO_MICRORREGIAO.csv"


def intervalo(periodo: str) -> tuple[date, date]:
    ini, fim = periodo.split()[0].split("-")
    return date(int(ini), 1, 1), date(int(fim), 12, 31)


def emitir(pasta: Path, saida: Path, periodo: str = "2022-2024") -> pd.DataFrame:
    taxas = pd.read_csv(pasta / ARQUIVO, sep=";", dtype={"codigo": str})
    taxas = taxas[(taxas["nivel"] == "microrregiao") & (taxas["periodo"] == periodo)]
    ini, fim = intervalo(periodo)
    entradas = {n: calcular_sha256(pasta / n) for n in (ARQUIVO, MUNICIPIOS, MAPA)}
    mun = pd.read_csv(pasta / MUNICIPIOS, sep=";", dtype={"codigo": str})
    mapa = pd.read_csv(pasta / MAPA, sep=";", dtype=str)[["municipio", "microrregiao"]]
    mun = mun[mun["periodo"] == periodo].merge(
        mapa, left_on="codigo", right_on="municipio", how="inner"
    )
    por_micro = {chave: g for chave, g in mun.groupby(["microrregiao", "sexo"])}
    ambiente = {**versoes_dependencias(), "python": platform.python_version()}
    commit = commit_git_atual(Path(__file__).resolve().parent)
    comando = f"python scripts/emitir_e0_nacional.py PASTA_EXPVIDA PASTA_SAIDA {periodo}"
    saida.mkdir(parents=True, exist_ok=True)
    linhas = []
    with (
        (saida / "resultados.jsonl").open("w", encoding="utf-8") as f_res,
        (saida / "certificados.jsonl").open("w", encoding="utf-8") as f_cert,
        (saida / "certificados_dqv_prov.jsonl").open("w", encoding="utf-8") as f_ld,
    ):
        for (codigo, sexo), grupo in taxas.groupby(["codigo", "sexo"]):
            g = grupo.set_index("idade_inicio").reindex(GRUPOS_INICIO)
            obitos, py = g["obitos"].fillna(0).tolist(), g["pessoas_ano"].fillna(0).tolist()
            res = calcular_esperanca_vida_ao_nascer(
                obitos, py, territorio_codigo=codigo, nivel_geografico="microrregiao",
                periodo_inicio=ini, periodo_fim=fim, sexo=str(sexo), fontes=[ARQUIVO],
            )
            f_res.write(res.model_dump_json() + "\n")
            sub = por_micro.get((codigo, sexo))
            estab = estabilidade_da_unidade(sub, sum(py)) if sub is not None else None
            cert = emitir_certificado_e0(
                res, obitos, py, entradas_sha256=entradas, commit_git=commit,
                estabilidade=estab, fonte_publica=True, ambiente=ambiente,
                malha_territorial="microrregioes IBGE (versao da malha nao registrada na fonte)",
                reexecucao=comando,
            )
            if cert is not None:
                f_cert.write(cert.model_dump_json() + "\n")
                f_ld.write(json.dumps(certificado_para_jsonld(cert), ensure_ascii=False) + "\n")
            met = cert.estabilidade.metricas if cert else {}
            linhas.append({
                "codigo": codigo, "sexo": sexo, "suprimido": res.suprimido, "e0": res.valor,
                "semi_intervalo": cert.incerteza.semi_intervalo if cert else None,
                "estabilidade": cert.estabilidade.indice if cert else None,
                "i2": met.get("i2"),
                "subunidades": met.get("subunidades_avaliaveis"),
                "maior_parcela": met.get("maior_parcela_populacao"),
                "loo_anos": met.get("desvio_leave_one_out_max_anos"),
                "adequacao": cert.adequacao if cert else None,
                "risco_privacidade": cert.privacidade.risco if cert else None,
                "certificado_id": cert.identificador() if cert else None,
                "certificado_id_cientifico": cert.identificador_cientifico() if cert else None,
            })
    resumo = pd.DataFrame(linhas)
    resumo.to_csv(saida / "resumo.csv", index=False)
    return resumo


def main() -> int:
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        return 2
    resumo = emitir(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:])
    print(f"resultados: {len(resumo)} | suprimidos: {int(resumo['suprimido'].sum())}")
    print(resumo["adequacao"].value_counts(dropna=False).sort_index().to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
