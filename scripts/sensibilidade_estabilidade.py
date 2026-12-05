"""Testa se a conclusão sobre estabilidade territorial depende de escolhas arbitrárias.

Uso: python scripts/sensibilidade_estabilidade.py PASTA_EXPVIDA PASTA_SAIDA

Pergunta: entre resultados com margem de erro estreita, quantos mudam mais de L anos se um
município sair da unidade? Varia o limiar L, o período, o mínimo de subunidades e a
cobertura mínima, e grava sensibilidade.csv.
"""

import importlib.util
import sys
import tempfile
from pathlib import Path

import pandas as pd

from mosaico_territorial.qualidade import estabilidade_territorial as et

_spec = importlib.util.spec_from_file_location(
    "emitir_e0_nacional", Path(__file__).resolve().parent / "emitir_e0_nacional.py"
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
emitir = _mod.emitir

PERIODOS = ["2000-2004", "2005-2009", "2010-2014", "2015-2019", "2020-2021 pandemia", "2022-2024"]
LIMIARES_ANOS = (0.5, 1.0, 1.5, 2.0)
CONFIGS = ((3, 0.5), (5, 0.5), (3, 0.3), (3, 0.7))  # (min subunidades, cobertura minima)
MARGEM_ESTREITA = 0.5


def principal(pasta: Path, saida: Path) -> pd.DataFrame:
    linhas = []
    for min_sub, min_cob in CONFIGS:
        et.MIN_SUBUNIDADES, et.MIN_COBERTURA = min_sub, min_cob
        for periodo in PERIODOS:
            with tempfile.TemporaryDirectory() as tmp:
                r = emitir(pasta, Path(tmp), periodo)
            a = r[r["estabilidade"].notna()]
            estreitos = a[a["semi_intervalo"] <= MARGEM_ESTREITA]
            for limiar in LIMIARES_ANOS:
                linhas.append({
                    "min_subunidades": min_sub, "cobertura_minima": min_cob,
                    "periodo": periodo, "limiar_anos": limiar,
                    "avaliados": len(a), "margem_estreita": len(estreitos),
                    "estreitos_instaveis": int((estreitos["loo_anos"] > limiar).sum()),
                    "fracao_estreitos_instaveis": (
                        float((estreitos["loo_anos"] > limiar).mean()) if len(estreitos) else None
                    ),
                    "spearman_margem_vs_influencia": float(
                        a["semi_intervalo"].corr(a["loo_anos"], method="spearman")
                    ),
                })
    tabela = pd.DataFrame(linhas)
    saida.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(saida / "sensibilidade.csv", index=False)
    return tabela


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    principal(Path(sys.argv[1]), Path(sys.argv[2]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
