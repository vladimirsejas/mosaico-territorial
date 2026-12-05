"""Tabelas de territórios e relações de hierarquia."""

from __future__ import annotations

import pandas as pd

from mosaico_territorial.contratos.territorio import Territorio
from mosaico_territorial.normalizacao.codigos import padronizar_codigo


def tabela_para_territorios(
    tabela: pd.DataFrame, *, coluna_codigo: str, coluna_nome: str, nivel: str,
    coluna_pai: str | None = None, tamanho_codigo: int | None = None,
) -> list[Territorio]:
    """Converte uma tabela em ``Territorio``s, recusando códigos duplicados."""
    codigos = [padronizar_codigo(v, tamanho=tamanho_codigo) for v in tabela[coluna_codigo]]
    if len(set(codigos)) != len(codigos):
        raise ValueError("Códigos territoriais duplicados na tabela.")
    pais = [None] * len(codigos)
    if coluna_pai:
        pais = [None if pd.isna(v) else padronizar_codigo(v) for v in tabela[coluna_pai]]
    return [
        Territorio(codigo=c, nome=str(n), nivel=nivel, codigo_pai=p)
        for c, n, p in zip(codigos, tabela[coluna_nome], pais, strict=True)
    ]


def verificar_hierarquia(filhos: list[Territorio], pais: list[Territorio]) -> list[str]:
    """Lista os filhos cujo ``codigo_pai`` não existe entre os pais informados."""
    existentes = {p.codigo for p in pais}
    return [f.codigo for f in filhos if f.codigo_pai is None or f.codigo_pai not in existentes]
