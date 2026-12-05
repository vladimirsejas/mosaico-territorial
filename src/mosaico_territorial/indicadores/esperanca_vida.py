"""Indicador de expectativa de vida ao nascer.

Liga o motor de sobrevivência próprio do Mosaico Territorial ao contrato comum
Resultado.
"""

from collections.abc import Sequence
from datetime import date
from math import isfinite

from mosaico_territorial.contratos import Resultado
from mosaico_territorial.motores import NUM_GRUPOS, esperanca_vida_com_incerteza


def calcular_esperanca_vida_ao_nascer(
    obitos: Sequence[float],
    pessoas_ano: Sequence[float],
    *,
    territorio_codigo: str,
    nivel_geografico: str,
    periodo_inicio: date,
    periodo_fim: date,
    sexo: str,
    fontes: Sequence[str],
    simulacoes: int = 200,
    semente: int = 20261124,
) -> Resultado:
    """Calcula e0 e IC 95% com o motor de sobrevivência do Mosaico Territorial.

    As listas devem seguir os grupos etários do motor:
    0, 1-4, 5-9, ..., 75-79 e 80+.
    """
    if sexo not in ("1", "2"):
        raise ValueError("sexo deve ser '1' (homens) ou '2' (mulheres).")
    if len(obitos) != NUM_GRUPOS or len(pessoas_ano) != NUM_GRUPOS:
        raise ValueError(f"obitos e pessoas_ano devem conter {NUM_GRUPOS} grupos etários.")
    if simulacoes < 20:
        raise ValueError("São necessárias pelo menos 20 simulações para estimar o intervalo.")
    if not fontes or any(not fonte.strip() for fonte in fontes):
        raise ValueError("Informe ao menos uma fonte identificada.")

    d = [float(valor) for valor in obitos]
    py = [float(valor) for valor in pessoas_ano]
    if any(not isfinite(valor) or valor < 0 for valor in d):
        raise ValueError("Óbitos devem ser valores finitos e não negativos.")
    if any(not isfinite(valor) for valor in py):
        raise ValueError("Pessoas-ano devem ser valores finitos.")

    metadados = {
        "indicador_id": "esperanca_vida_ao_nascer",
        "territorio_codigo": territorio_codigo,
        "nivel_geografico": nivel_geografico,
        "periodo_inicio": periodo_inicio,
        "periodo_fim": periodo_fim,
        "sexo": sexo,
        "unidade": "anos",
        "natureza": "estimado",
        "fontes": tuple(fontes),
        "metodo": "motores.sobrevivencia (tabua abreviada de Chiang + simulacao de Poisson)",
        "versao_metodo": (
            f"motor-sobrevivencia=1; simulacoes={simulacoes}; semente={semente}"
        ),
    }

    if any(valor <= 0 for valor in py):
        return Resultado(
            **metadados,
            suprimido=True,
            motivo_supressao="pessoas-ano ausentes ou não positivas em ao menos um grupo etário",
        )

    estimativa = esperanca_vida_com_incerteza(d, py, sexo, simulacoes=simulacoes, semente=semente)
    if estimativa is None:
        return Resultado(
            **metadados,
            suprimido=True,
            motivo_supressao="não foi possível calcular a tábua de vida com esses dados",
        )

    valor = estimativa.e0
    inferior = estimativa.inferior
    superior = estimativa.superior
    if not all(isfinite(numero) for numero in (valor, inferior, superior)):
        return Resultado(
            **metadados,
            suprimido=True,
            motivo_supressao="intervalo de incerteza não calculável com as simulações disponíveis",
        )

    return Resultado(
        **metadados,
        valor=valor,
        limite_inferior=inferior,
        limite_superior=superior,
    )
