"""Avaliação de risco de divulgação de contagens pequenas (regra de célula mínima).

Convenção usada: não se publicam contagens de óbitos abaixo de 10 (nove ou menos), como
fazem as estatísticas vitais dos EUA no CDC WONDER. O limiar é uma convenção, não uma
garantia formal de privacidade; ele é registrado no certificado.

Fail-closed: o valor exato da menor célula só aparece no certificado se for >= limiar.
Quando a fonte é restrita (não pública), células pequenas elevam o risco; quando é
pública (ex.: SIM aberto), o risco de reidentificação adicional é baixo, mas a supressão
da célula pequena no certificado continua valendo.
"""

from __future__ import annotations

from collections.abc import Sequence

from mosaico_territorial.contratos.certificado import CertPrivacidade

LIMIAR_PADRAO = 10


def avaliar_privacidade(
    celulas: Sequence[float], *, fonte_publica: bool, limiar: int = LIMIAR_PADRAO
) -> tuple[CertPrivacidade, float | None, bool]:
    """Devolve (privacidade, menor célula publicável, se a menor célula foi suprimida)."""
    positivas = [float(c) for c in celulas if c > 0]
    pequenas = sum(1 for c in positivas if c < limiar)
    total = sum(positivas)
    menor = min(positivas) if positivas else None
    suprimida = menor is not None and menor < limiar

    if fonte_publica:
        risco = "baixo"
        base = "fonte publica de dados abertos; risco adicional baixo"
    elif total < limiar or pequenas >= 4:
        risco, base = "alto", "fonte restrita com 4 ou mais celulas pequenas (ou total pequeno)"
    elif pequenas >= 1:
        risco, base = "medio", "fonte restrita com 1 a 3 celulas pequenas"
    else:
        risco, base = "baixo", "fonte restrita sem celulas pequenas"
    regra = (
        f"heuristica v1: celula pequena = 1 a {limiar - 1} obitos (convencao do CDC WONDER); "
        f"{base}; menor celula suprimida no certificado se abaixo do limiar; "
        "nao e garantia formal de privacidade"
    )
    privacidade = CertPrivacidade(
        risco=risco,
        regra=regra,
        limiar_celula=limiar,
        fonte_publica=fonte_publica,
        celulas_abaixo_limiar=pequenas,
    )
    return privacidade, (None if suprimida else menor), suprimida
