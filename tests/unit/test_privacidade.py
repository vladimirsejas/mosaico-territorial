from mosaico_territorial.qualidade.privacidade import avaliar_privacidade


def test_sem_celulas_pequenas_publica_a_menor_celula():
    p, menor, suprimida = avaliar_privacidade([50, 20, 10, 300], fonte_publica=False)
    assert p.risco == "baixo" and menor == 10 and not suprimida


def test_niveis_de_risco_em_fonte_restrita():
    assert avaliar_privacidade([5, 50, 90], fonte_publica=False)[0].risco == "medio"
    assert avaliar_privacidade([1, 2, 3, 9, 500], fonte_publica=False)[0].risco == "alto"
    assert avaliar_privacidade([3, 4], fonte_publica=False)[0].risco == "alto"  # total pequeno


def test_nove_e_pequeno_dez_nao():
    assert avaliar_privacidade([9, 100], fonte_publica=False)[0].celulas_abaixo_limiar == 1
    assert avaliar_privacidade([10, 100], fonte_publica=False)[0].celulas_abaixo_limiar == 0


def test_zeros_nao_contam_como_celula_pequena():
    p, menor, suprimida = avaliar_privacidade([0, 0, 40, 60], fonte_publica=False)
    assert p.celulas_abaixo_limiar == 0 and menor == 40 and not suprimida
