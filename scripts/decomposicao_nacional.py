"""Decomposição de Arriaga por microrregião e sensibilidade aos denominadores.

Compara 2015-2019 (referência) com 2022-2024 nas 558 microrregiões, por sexo, a partir de
BRASIL_taxas_por_idade.csv. Também mede quanto a esperança de vida de 2022-2024 mudaria se as
pessoas-ano desse período estivessem superestimadas em 2%, 4% ou 6%.

Uso: python scripts/decomposicao_nacional.py PASTA_EXPVIDA PASTA_SAIDA
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from mosaico_territorial.motores.arriaga import decomposicao_arriaga
from mosaico_territorial.motores.sobrevivencia import GRUPOS_INICIO, tabua_de_vida

REF, POS = "2015-2019", "2022-2024"
REGIAO = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
EXCESSOS = (0.02, 0.04, 0.06)


def _serie(g: pd.DataFrame):
    g = g.set_index("idade_inicio").reindex(GRUPOS_INICIO)
    return g["obitos"].fillna(0).to_numpy(float), g["pessoas_ano"].fillna(0).to_numpy(float)


def main() -> int:
    pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
    t = pd.read_csv(pasta / "BRASIL_taxas_por_idade.csv", sep=";", dtype={"codigo": str})
    t = t[t["periodo"].isin([REF, POS]) & t["nivel"].isin(["microrregiao", "brasil"])]
    linhas = []
    for (nivel, cod, sexo), g in t.groupby(["nivel", "codigo", "sexo"]):
        a, b = g[g.periodo == REF], g[g.periodo == POS]
        if a.empty or b.empty:
            continue
        d1, p1 = _serie(a)
        d2, p2 = _serie(b)
        try:
            r = decomposicao_arriaga(d1, p1, d2, p2, str(sexo))
        except ValueError:
            continue
        linha = {"nivel": nivel, "codigo": cod, "sexo": int(sexo), **r}
        for s in EXCESSOS:
            e = float(np.ravel(tabua_de_vida(d2, p2 * (1 - s), str(sexo)))[0])
            linha[f"queda_e0_se_pop_{int(s * 100)}pct_maior"] = r["e0_2"] - e
        linhas.append(linha)
    df = pd.DataFrame(linhas)
    saida.mkdir(parents=True, exist_ok=True)
    df.to_csv(saida / "arriaga_2015_2019_vs_2022_2024.csv", index=False)
    mic = df[df.nivel == "microrregiao"].copy()
    mic["regiao"] = mic.codigo.str[0].map(REGIAO)
    faixas = ["0 anos", "1-4 anos", "5-14 anos", "15-39 anos", "40-64 anos", "65 anos ou mais"]
    pd.set_option("display.width", 200)
    brasil = df[df.nivel == "brasil"][["sexo", "e0_1", "e0_2", "total", *faixas]]
    print("BRASIL")
    print(brasil.round(3).to_string(index=False))
    por_regiao = mic.groupby(["sexo", "regiao"])[["total", *faixas]].median()
    print("MEDIANA POR REGIAO E SEXO")
    print(por_regiao.round(3).to_string())
    colunas = [c for c in mic.columns if c.startswith("queda_e0")]
    print("SENSIBILIDADE DENOMINADOR (queda mediana de e0, anos)")
    print(mic.groupby("sexo")[colunas].median().round(2).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
