"""Estabilidade territorial de um indicador agregado: o número esconde diferenças internas?

Para uma unidade (ex.: microrregião) formada por subunidades (municípios), mede o quanto
a variação do indicador entre as subunidades excede o que o ruído amostral explicaria.
É o excesso de heterogeneidade de Cochran (I²), usado em meta-análise, aplicado ao
problema da unidade de área modificável: se I² é alto, redesenhar a unidade mudaria o
número de forma real, não por acaso.

Índice = 1 - I². Vale 1 quando toda a diferença entre subunidades cabe no ruído e cai
para 0 quando a heterogeneidade é real e dominante. É uma medida de sensibilidade à
agregação (proxy do efeito de zoneamento), não um teste completo de MAUP com malhas
alternativas; o certificado declara isso.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from mosaico_territorial.contratos.certificado import CertEstabilidade

Z95 = 1.959964
MIN_SUBUNIDADES = 3
MIN_COBERTURA = 0.5
METODO = (
    "heterogeneidade de Cochran (I2) do indicador entre subunidades com erro padrao "
    "estimado, mais influencia leave-one-out; indice = 1 - I2"
)


def estabilidade_da_unidade(sub: pd.DataFrame, pessoas_ano_total: float) -> CertEstabilidade:
    """Calcula a estabilidade de uma unidade a partir de suas subunidades.

    ``sub`` precisa das colunas ``e0``, ``e0_ic_inf``, ``e0_ic_sup`` e ``pessoas_ano``
    (uma linha por subunidade). Subunidades sem intervalo não entram no I².
    """
    avaliaveis = sub.dropna(subset=["e0", "e0_ic_inf", "e0_ic_sup"]).copy()
    k = len(avaliaveis)
    soma_pa = float(avaliaveis["pessoas_ano"].sum())
    cobertura = soma_pa / pessoas_ano_total if pessoas_ano_total else 0.0
    if k < MIN_SUBUNIDADES or cobertura < MIN_COBERTURA:
        return CertEstabilidade(
            status="nao_avaliada",
            metodo=METODO,
            metricas={"subunidades_avaliaveis": float(k), "cobertura_populacao": cobertura},
            nota=(
                f"avaliavel exige ao menos {MIN_SUBUNIDADES} subunidades com intervalo "
                f"cobrindo {MIN_COBERTURA:.0%} da populacao"
            ),
        )
    se = ((avaliaveis["e0_ic_sup"] - avaliaveis["e0_ic_inf"]) / (2 * Z95)).clip(lower=1e-6)
    w = 1.0 / se**2
    e = avaliaveis["e0"].to_numpy()
    media = float(np.average(e, weights=w))
    q = float((w * (e - media) ** 2).sum())
    i2 = max(0.0, (q - (k - 1)) / q) if q > 0 else 0.0

    pa = avaliaveis["pessoas_ano"].to_numpy()
    media_pop = float(np.average(e, weights=pa))
    desvios = [
        abs(float(np.average(np.delete(e, i), weights=np.delete(pa, i))) - media_pop)
        for i in range(k)
    ]
    mais_influente = ""
    if "codigo" in avaliaveis.columns:
        codigo = str(avaliaveis["codigo"].iloc[int(np.argmax(desvios))])
        mais_influente = f"municipio mais influente: {codigo}; "
    return CertEstabilidade(
        status="avaliada",
        indice=1.0 - i2,
        metodo=METODO,
        metricas={
            "i2": i2,
            "q": q,
            "subunidades_avaliaveis": float(k),
            "cobertura_populacao": cobertura,
            "maior_parcela_populacao": float(pa.max() / pa.sum()),
            "desvio_leave_one_out_max_anos": float(max(desvios)),
        },
        nota=(
            mais_influente
            + "proxy de sensibilidade a agregacao; nao substitui teste com malhas alternativas"
        ),
    )
