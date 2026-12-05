"""Adaptadores de leitura para fontes de dados locais."""

from mosaico_territorial.ingestao.arquivos import (
    COLUNAS_CODIGO_PADRAO,
    inspecionar_tabela,
    ler_tabela,
)

__all__ = ["COLUNAS_CODIGO_PADRAO", "inspecionar_tabela", "ler_tabela"]
