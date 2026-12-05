"""Carregamento e validação inicial de configurações."""

from pathlib import Path
from typing import Any

import yaml


def carregar_configuracao(caminho: str | Path) -> dict[str, Any]:
    """Carrega um arquivo YAML e exige um objeto no nível raiz."""
    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo de configuração não encontrado: {arquivo}")

    with arquivo.open("r", encoding="utf-8") as stream:
        dados = yaml.safe_load(stream)

    if not isinstance(dados, dict):
        raise ValueError("A configuração deve conter um objeto YAML no nível raiz.")

    return dados
