"""Contratos de domínio compartilhados pelo projeto."""

from mosaico_territorial.contratos.execucao import Execucao
from mosaico_territorial.contratos.fonte import FonteDados
from mosaico_territorial.contratos.indicador import Indicador
from mosaico_territorial.contratos.resultado import Natureza, Resultado
from mosaico_territorial.contratos.territorio import Territorio

__all__ = ["Execucao", "FonteDados", "Indicador", "Natureza", "Resultado", "Territorio"]
