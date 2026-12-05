"""Valida o motor de sobrevivência contra o EXPVIDA no Brasil inteiro.

Uso: python scripts/validar_expvida_nacional.py CAMINHO_DA_PASTA_EXPVIDA

Lê BRASIL_taxas_por_idade.csv (óbitos e pessoas-ano por faixa etária) e confere o e0
recalculado com o e0 publicado em BRASIL_microrregioes.csv e BRASIL_ufs_e_brasil.csv.
A tolerância é de 0,000051 ano, por causa do arredondamento em 4 casas decimais.
"""

import sys
from pathlib import Path

import pandas as pd

from mosaico_territorial.motores import GRUPOS_INICIO, tabua_de_vida

TOLERANCIA = 5.1e-5
CHAVE = ["nivel", "codigo", "periodo", "sexo"]


def ler(pasta: Path, nome: str) -> pd.DataFrame:
    return pd.read_csv(pasta / nome, sep=";", dtype={"codigo": str})


def validar(pasta: Path) -> pd.DataFrame:
    taxas = ler(pasta, "BRASIL_taxas_por_idade.csv")
    ufs = ler(pasta, "BRASIL_ufs_e_brasil.csv")
    ufs["codigo"] = ufs["uf"]  # as taxas identificam estados pela sigla
    ref = pd.concat([ler(pasta, "BRASIL_microrregioes.csv"), ufs])
    ref["sexo"] = ref["sexo"].astype(int)

    linhas = []
    for chave, grupo in taxas.groupby(CHAVE):
        grupo = grupo.set_index("idade_inicio").reindex(GRUPOS_INICIO)
        obitos = grupo["obitos"].to_numpy()
        pessoas_ano = grupo["pessoas_ano"].to_numpy()
        e0 = tabua_de_vida(obitos, pessoas_ano, str(chave[3]))[0]
        linhas.append((*chave, e0))
    calculado = pd.DataFrame(linhas, columns=[*CHAVE, "e0_calculado"])
    calculado["sexo"] = calculado["sexo"].astype(int)

    comparacao = calculado.merge(ref[[*CHAVE, "e0"]], on=CHAVE)
    comparacao["diferenca"] = (comparacao["e0_calculado"] - comparacao["e0"]).abs()
    ambos_sem_valor = comparacao["e0_calculado"].isna() & comparacao["e0"].isna()
    comparacao["ok"] = (comparacao["diferenca"] <= TOLERANCIA) | ambos_sem_valor
    return comparacao


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    resultado = validar(Path(sys.argv[1]))
    total, ok = len(resultado), int(resultado["ok"].sum())
    print(f"comparados: {total} | dentro da tolerância: {ok} | diferença máxima: "
          f"{resultado['diferenca'].max():.7f}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
