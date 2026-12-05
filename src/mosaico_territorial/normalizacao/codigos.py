"""Padronização de identificadores territoriais.

Identificadores territoriais são texto, nunca número: zeros à esquerda importam e
planilhas costumam estragá-los (3543907.0, 03543907). Estas funções leem o valor
como veio, removem só o que é artefato de formatação e recusam o que for ambíguo.
"""

from __future__ import annotations

import re

import pandas as pd

_ARTEFATO_DECIMAL = re.compile(r"^(\d+)\.0+$")
_PESOS_DV = (1, 2, 1, 2, 1, 2)


def padronizar_codigo(valor: object, *, tamanho: int | None = None, preencher: bool = False) -> str:
    """Devolve o código como texto de dígitos.

    ``tamanho`` exige um número exato de dígitos. Zeros à esquerda só são
    acrescentados com ``preencher=True``, e apenas quando o valor chegou como número
    (perda de zeros por leitura numérica); texto com tamanho errado é recusado.
    """
    if valor is None or (not isinstance(valor, str) and pd.isna(valor)):
        raise ValueError("Código territorial ausente.")
    veio_como_numero = not isinstance(valor, str)
    texto = str(valor).strip()
    achado = _ARTEFATO_DECIMAL.match(texto)
    if achado:
        texto = achado.group(1)
    if not texto:
        raise ValueError("Código territorial vazio.")
    if not texto.isdigit():
        raise ValueError(f"Código territorial deve conter apenas dígitos: {texto!r}.")
    if tamanho is not None and len(texto) != tamanho:
        if preencher and veio_como_numero and len(texto) < tamanho:
            texto = texto.zfill(tamanho)
        else:
            raise ValueError(
                f"Código territorial deve ter {tamanho} dígitos, recebido {texto!r}."
            )
    return texto


def digito_verificador_municipio(codigo6: str) -> int:
    """Dígito verificador do código municipal do IBGE (sétimo dígito)."""
    if len(codigo6) != 6 or not codigo6.isdigit():
        raise ValueError("São necessários seis dígitos para calcular o dígito verificador.")
    soma = 0
    for digito, peso in zip(codigo6, _PESOS_DV, strict=True):
        produto = int(digito) * peso
        soma += produto // 10 + produto % 10
    return (10 - soma % 10) % 10


def validar_municipio_ibge(codigo: object) -> str:
    """Confere os sete dígitos e o dígito verificador de um município do IBGE."""
    texto = padronizar_codigo(codigo, tamanho=7)
    if digito_verificador_municipio(texto[:6]) != int(texto[6]):
        raise ValueError(f"Dígito verificador inválido para o município {texto}.")
    return texto


def municipio_seis_para_sete(codigo6: object) -> str:
    """Completa o código de seis dígitos (usado no SIM e no SINASC) com o verificador."""
    texto = padronizar_codigo(codigo6, tamanho=6)
    return texto + str(digito_verificador_municipio(texto))
