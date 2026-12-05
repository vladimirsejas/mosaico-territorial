"""Cenários de subregistro de óbitos: quanto a esperança de vida mudaria.

O subregistro é fonte de incerteza não quantificada no laudo. Aqui ele vira cenário explícito:
os óbitos de todas as idades são multiplicados por 1/(1-s). É um cenário uniforme, não uma
estimativa do subregistro real (que varia com idade e lugar).

Uso: python scripts/sensibilidade_subregistro.py PASTA_EXPVIDA RESUMO_CSV PASTA_SAIDA [PERIODO]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from mosaico_territorial.motores.sobrevivencia import tabua_de_vida

ARQUIVO = "BRASIL_taxas_por_idade.csv"
CENARIOS = (0.05, 0.10, 0.20)
REGIOES = {
    "Sudeste (SP)": "SP",
    "Nordeste (BA)": "BA",
    "Norte (PA)": "PA",
    "Sul (RS)": "RS",
    "Centro-Oeste (GO)": "GO",
}


def main() -> int:
    pasta, resumo_csv, saida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    periodo = sys.argv[4] if len(sys.argv) > 4 else "2022-2024"
    taxas = pd.read_csv(pasta / ARQUIVO, sep=";", dtype={"codigo": str})
    taxas = taxas[(taxas["nivel"] == "microrregiao") & (taxas["periodo"] == periodo)]
    resumo = pd.read_csv(resumo_csv, dtype={"codigo": str})
    ufs = pd.read_csv(pasta / "BRASIL_microrregioes.csv", sep=";", dtype={"codigo": str})
    ufs = ufs[["codigo", "uf"]].drop_duplicates()
    semi = resumo.set_index(["codigo", "sexo"])["semi_intervalo"]
    linhas = []
    for (codigo, sexo), g in taxas.groupby(["codigo", "sexo"]):
        g = g.sort_values("idade_inicio")
        ob = g["obitos"].fillna(0).to_numpy(float)
        py = g["pessoas_ano"].fillna(0).to_numpy(float)
        if len(ob) != 18:
            continue
        base = float(np.ravel(tabua_de_vida(ob, py, str(sexo)))[0])
        for s in CENARIOS:
            e = float(np.ravel(tabua_de_vida(ob / (1 - s), py, str(sexo)))[0])
            linhas.append(
                {
                    "codigo": codigo,
                    "sexo": sexo,
                    "cenario": s,
                    "e0_base": base,
                    "e0_cenario": e,
                    "queda_anos": base - e,
                    "semi_intervalo": semi.get((codigo, int(sexo)), np.nan),
                }
            )
    df = pd.DataFrame(linhas).merge(ufs, on="codigo", how="left")
    df["queda_maior_que_ic"] = df["queda_anos"] > df["semi_intervalo"]
    saida.mkdir(parents=True, exist_ok=True)
    df.to_csv(saida / "sensibilidade_subregistro.csv", index=False)
    out = (
        df[df["uf"].isin(REGIOES.values())]
        .groupby(["uf", "cenario"])
        .agg(
            queda_mediana=("queda_anos", "median"),
            pct_queda_maior_que_ic=("queda_maior_que_ic", "mean"),
        )
    )
    out["pct_queda_maior_que_ic"] = (100 * out["pct_queda_maior_que_ic"]).round(1)
    print(out.round(2).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
