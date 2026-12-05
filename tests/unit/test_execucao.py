"""Testes do contrato de execução."""

from datetime import UTC

from mosaico_territorial.contratos import Execucao


def test_execucao_gera_identificador_e_data_com_fuso() -> None:
    execucao = Execucao(versao_software="0.1.0")

    assert execucao.id is not None
    assert execucao.iniciada_em.tzinfo == UTC
    assert execucao.status == "iniciada"
