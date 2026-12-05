"""Emissor do Certificado Territorial para a expectativa de vida ao nascer."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from mosaico_territorial.contratos.certificado import (
    CertCompletude,
    CertEstabilidade,
    CertificadoTerritorial,
    CertIncerteza,
    CertPrivacidade,
    CertProveniencia,
)
from mosaico_territorial.contratos.resultado import Resultado
from mosaico_territorial.motores import contribuicao_por_faixa

Z95 = 1.959964
LIMIAR_CELULA = 5
# Regra v0 (a revisar com validação): largura do semi-intervalo de 95%, em anos de e0.
LIMITES_ADEQUACAO = ((0.5, "A"), (1.0, "B"), (2.0, "C"))
LIMITE_INFLUENCIA_ANOS = 1.0
REGRA_ADEQUACAO = (
    "v0.3 (provisoria): semi-intervalo 95% <= 0,5 ano = A; <= 1,0 = B; <= 2,0 = C; acima "
    "disso ou faixa etaria sem pessoas-ano = D. Se a estabilidade territorial foi avaliada e "
    "retirar um unico municipio muda o valor da unidade em mais de 1 ano, rebaixa um nivel "
    "(minimo D). Estabilidade nao avaliada nao altera a nota."
)


def classificar_adequacao(
    semi_intervalo: float, completo: bool, influencia_anos: float | None = None
) -> str:
    if not completo:
        return "D"
    letra = "D"
    for limite, candidata in LIMITES_ADEQUACAO:
        if semi_intervalo <= limite:
            letra = candidata
            break
    if influencia_anos is not None and influencia_anos > LIMITE_INFLUENCIA_ANOS:
        letra = "ABCD"[min(3, "ABCD".index(letra) + 1)]
    return letra


def emitir_certificado_e0(
    resultado: Resultado,
    obitos: Sequence[float],
    pessoas_ano: Sequence[float],
    *,
    entradas_sha256: Mapping[str, str],
    commit_git: str | None,
    malha_territorial: str,
    reexecucao: str,
    semente: int = 20261124,
    estabilidade: CertEstabilidade | None = None,
) -> CertificadoTerritorial | None:
    """Emite o laudo de um Resultado de e0. Devolve None se o resultado foi suprimido."""
    if resultado.suprimido:
        return None
    assert resultado.valor is not None
    assert resultado.limite_inferior is not None and resultado.limite_superior is not None
    semi = (resultado.limite_superior - resultado.limite_inferior) / 2.0
    contribuicoes = contribuicao_por_faixa(
        obitos, pessoas_ano, resultado.sexo or "", semente=semente
    )
    positivas = [float(o) for o in obitos if o > 0]
    sem_obitos = sum(1 for o in obitos if o <= 0)
    completo = all(p > 0 for p in pessoas_ano)
    celula_min = min(positivas) if positivas else None
    avaliada = estabilidade is not None and estabilidade.status == "avaliada"
    influencia = (
        estabilidade.metricas.get("desvio_leave_one_out_max_anos") if avaliada else None
    )
    risco = "medio" if celula_min is not None and celula_min < LIMIAR_CELULA else "baixo"

    return CertificadoTerritorial(
        indicador_id=resultado.indicador_id,
        territorio_codigo=resultado.territorio_codigo,
        periodo=f"{resultado.periodo_inicio.isoformat()}/{resultado.periodo_fim.isoformat()}",
        sexo=resultado.sexo,
        valor=resultado.valor,
        unidade=resultado.unidade,
        incerteza=CertIncerteza(
            incerteza_padrao=semi / Z95,
            semi_intervalo=semi,
            nivel_confianca=0.95,
            metodo="simulacao de Poisson dos obitos (percentis 2,5 e 97,5; GUM suplemento 1)",
            contribuicoes=contribuicoes,
            fontes_nao_quantificadas=(
                "subnotificacao e erro de classificacao dos obitos",
                "erro na estimativa da populacao (denominador)",
                "erro na idade declarada",
            ),
        ),
        estabilidade=estabilidade
        or CertEstabilidade(status="nao_avaliada", nota="nao calculada nesta emissao"),
        completude=CertCompletude(
            total_obitos=float(sum(obitos)),
            faixas_sem_obitos=sem_obitos,
            faixas_total=len(obitos),
            menor_celula_positiva=celula_min,
        ),
        privacidade=CertPrivacidade(
            risco=risco,
            regra=(
                f"heuristica v0: risco medio se alguma celula de obitos por faixa etaria "
                f"tem entre 1 e {LIMIAR_CELULA - 1} obitos; nao e garantia formal de privacidade"
            ),
            limiar_celula=LIMIAR_CELULA,
        ),
        proveniencia=CertProveniencia(
            entradas_sha256=dict(entradas_sha256),
            commit_git=commit_git,
            versao_metodo=resultado.versao_metodo,
            malha_territorial=malha_territorial,
            reexecucao=reexecucao,
        ),
        adequacao=classificar_adequacao(semi, completo, influencia),
        adequacao_regra=REGRA_ADEQUACAO,
        componentes_avaliados=(
            ("incerteza", "completude", "privacidade")
            + (("estabilidade",) if avaliada else ())
        ),
    )
