"""Separa dominância de um município de instabilidade genuína.

Uso: python scripts/separar_dominancia.py PASTA_EXPVIDA PASTA_SAIDA

Entre resultados de margem estreita, compara a fração com influência > L anos conforme a
parcela da população do maior município (baixa, média, alta) e conforme o número de
municípios. Se a instabilidade persiste onde nenhum município domina, ela não é só
dominância. Grava dominancia.csv.
"""

import importlib.util
import sys
import tempfile
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location(
    "emitir_e0_nacional", Path(__file__).resolve().parent / "emitir_e0_nacional.py"
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

PERIODOS = ["2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024"]
CORTES_PARCELA = (0.0, 0.3, 0.5, 1.0)
ROTULOS = ("menor que 30%", "30% a 50%", "50% ou mais")


def principal(pasta: Path, saida: Path) -> pd.DataFrame:
    partes = []
    for periodo in PERIODOS:
        with tempfile.TemporaryDirectory() as tmp:
            r = _mod.emitir(pasta, Path(tmp), periodo)
        r["periodo"] = periodo
        partes.append(r[r["estabilidade"].notna()])
    dados = pd.concat(partes, ignore_index=True)
    dados["faixa_parcela"] = pd.cut(
        dados["maior_parcela"], CORTES_PARCELA, labels=ROTULOS, include_lowest=True
    )
    estreitos = dados[dados["semi_intervalo"] <= 0.5]
    linhas = []
    for faixa, g in estreitos.groupby("faixa_parcela", observed=True):
        linhas.append({
            "parcela_do_maior_municipio": faixa, "resultados": len(g),
            "mediana_influencia_anos": g["loo_anos"].median(),
            "fracao_acima_de_1_ano": float((g["loo_anos"] > 1).mean()),
            "fracao_acima_de_0_5_ano": float((g["loo_anos"] > 0.5).mean()),
            "mediana_municipios": g["subunidades"].median(),
        })
    tabela = pd.DataFrame(linhas)
    saida.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(saida / "dominancia.csv", index=False)
    dados.to_csv(saida / "dominancia_dados.csv", index=False)
    return tabela


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    print(principal(Path(sys.argv[1]), Path(sys.argv[2])).round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
