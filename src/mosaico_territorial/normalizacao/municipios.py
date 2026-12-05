"""Validação de códigos oficiais de municípios do IBGE."""

import pandas as pd


def normalizar_codigo_ibge_municipio(codigo: object) -> str:
    """Remove espaços externos e valida o formato de sete dígitos.

    A função não tenta adivinhar códigos incompletos, não completa zeros e
    não consulta tabelas de correspondência. A validação do dígito verificador
    e a resolução de códigos históricos pertencem a etapas próprias.
    """
    if codigo is None or pd.isna(codigo):
        raise ValueError("Código municipal ausente.")

    valor = str(codigo).strip()

    if not valor:
        raise ValueError("Código municipal vazio.")

    if len(valor) != 7 or not valor.isdigit():
        raise ValueError(
            f"Código municipal IBGE deve conter sete dígitos: {valor!r}."
        )

    return valor
