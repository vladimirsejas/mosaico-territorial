"""Testes do carregamento de configuração."""

from pathlib import Path

import pytest

from mosaico_territorial.config import carregar_configuracao


def test_carrega_yaml_valido(tmp_path: Path) -> None:
    arquivo = tmp_path / "config.yml"
    arquivo.write_text("projeto:\n  nome: teste\n", encoding="utf-8")

    assert carregar_configuracao(arquivo) == {"projeto": {"nome": "teste"}}


def test_rejeita_raiz_yaml_que_nao_seja_objeto(tmp_path: Path) -> None:
    arquivo = tmp_path / "config.yml"
    arquivo.write_text("- item\n", encoding="utf-8")

    with pytest.raises(ValueError):
        carregar_configuracao(arquivo)
