"""Leitura controlada de tabelas CSV e Parquet."""

from collections.abc import Sequence
from pathlib import Path

import pandas as pd

COLUNAS_CODIGO_PADRAO = frozenset(
    {
        "CODMUN",
        "COD_MUN",
        "CO_MUN",
        "MUNIC_RES",
        "CODIGO_MUNICIPIO",
        "codigo_municipio",
        "cod_mun",
    }
)

_FORMATOS_SUPORTADOS = {".csv", ".parquet"}


def _colunas_codigo(
    colunas: Sequence[str] | None,
    nomes_disponiveis: Sequence[str],
) -> set[str]:
    """Combina identificadores conhecidos com os informados pelo chamador."""
    disponiveis = set(nomes_disponiveis)
    automaticas = COLUNAS_CODIGO_PADRAO.intersection(disponiveis)
    solicitadas = set(colunas or ())
    inexistentes = solicitadas.difference(disponiveis)

    if inexistentes:
        nomes = ", ".join(sorted(inexistentes))
        raise ValueError(f"Colunas de código não encontradas: {nomes}")

    return automaticas.union(solicitadas)


def ler_tabela(
    caminho: str | Path,
    *,
    colunas_codigo: Sequence[str] | None = None,
) -> pd.DataFrame:
    """Lê CSV ou Parquet preservando como texto os códigos territoriais.

    A função não altera nomes de colunas nem infere significado científico.
    Para CSV, a codificação padrão é UTF-8. Para outros formatos, use um
    adaptador específico em vez de tentar uma leitura permissiva.
    """
    arquivo = Path(caminho)

    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {arquivo}")

    extensao = arquivo.suffix.lower()
    if extensao not in _FORMATOS_SUPORTADOS:
        formatos = ", ".join(sorted(_FORMATOS_SUPORTADOS))
        raise ValueError(f"Formato não suportado: {extensao or '(sem extensão)'}. Use {formatos}.")

    if extensao == ".csv":
        cabecalho = pd.read_csv(arquivo, nrows=0, encoding="utf-8")
        if len(cabecalho.columns) == 0:
            raise ValueError("O CSV não possui colunas.")
        codigos = _colunas_codigo(colunas_codigo, cabecalho.columns)
        tipos = {nome: "string" for nome in codigos}
        tabela = pd.read_csv(arquivo, encoding="utf-8", dtype=tipos)
    else:
        tabela = pd.read_parquet(arquivo)
        codigos = _colunas_codigo(colunas_codigo, tabela.columns)
        for nome in codigos:
            tabela[nome] = tabela[nome].astype("string")

    if tabela.empty:
        raise ValueError("O arquivo não contém registros.")

    if not tabela.columns.is_unique:
        raise ValueError("O arquivo contém nomes de colunas duplicados.")

    return tabela


def inspecionar_tabela(tabela: pd.DataFrame) -> dict[str, object]:
    """Produz um resumo estrutural sem modificar os dados."""
    return {
        "linhas": int(len(tabela)),
        "colunas": int(len(tabela.columns)),
        "nomes_colunas": [str(nome) for nome in tabela.columns],
        "nulos_por_coluna": {
            str(nome): int(quantidade)
            for nome, quantidade in tabela.isna().sum().items()
        },
        "duplicatas": int(tabela.duplicated().sum()),
    }
