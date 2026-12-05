"""Experimento Mosaico 001: o laudo em cinco regiões do Brasil.

Lê o resumo da emissão nacional (emitir_e0_nacional.py) e a lista de microrregiões do
EXPVIDA, e resume por região: nota de adequação, incerteza, estabilidade e privacidade.

Uso: python scripts/experimento_001.py RESUMO_CSV BRASIL_microrregioes.csv PASTA_SAIDA
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REGIOES = {
    "Sudeste (SP)": "SP",
    "Nordeste (BA)": "BA",
    "Norte (PA)": "PA",
    "Sul (RS)": "RS",
    "Centro-Oeste (GO)": "GO",
}


def main() -> int:
    resumo = pd.read_csv(sys.argv[1], dtype={"codigo": str})
    micro = pd.read_csv(sys.argv[2], sep=";", dtype={"codigo": str})
    ufs = micro[["codigo", "uf"]].drop_duplicates()
    df = resumo.merge(ufs, on="codigo", how="left")
    linhas = []
    for regiao, uf in REGIOES.items():
        d = df[df["uf"] == uf]
        n = len(d)
        linhas.append(
            {
                "regiao": regiao,
                "laudos": n,
                "semi_intervalo_mediano": round(d["semi_intervalo"].median(), 2),
                "e0_mediana": round(d["e0"].median(), 2),
                "nota_A": int((d["adequacao"] == "A").sum()),
                "nota_B": int((d["adequacao"] == "B").sum()),
                "nota_C": int((d["adequacao"] == "C").sum()),
                "nota_D": int((d["adequacao"] == "D").sum()),
                "estabilidade_avaliada_%": round(100 * d["estabilidade"].notna().mean(), 1),
                "estabilidade_mediana": round(d["estabilidade"].median(), 2),
                "influencia_maior_que_1_ano_%": round(100 * (d["loo_anos"] > 1).mean(), 1),
            }
        )
    out = pd.DataFrame(linhas)
    saida = Path(sys.argv[3])
    saida.mkdir(parents=True, exist_ok=True)
    out.to_csv(saida / "experimento_001.csv", index=False)
    print(out.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
