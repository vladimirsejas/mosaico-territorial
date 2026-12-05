"""Manifesto de execução: liga entradas, parâmetros, versões e saídas de uma análise."""

import subprocess
from collections.abc import Iterable, Sequence
from importlib import metadata
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from mosaico_territorial.contratos import Execucao
from mosaico_territorial.procedencia.manifesto import ManifestoArquivo, criar_manifesto_arquivo

DEPENDENCIAS_PADRAO = (
    "mosaico-territorial", "mosaico-sus", "pandas", "pyarrow", "pydantic", "PyYAML"
)


class ManifestoExecucao(BaseModel):
    """Tudo o que é preciso para reproduzir e auditar uma execução."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    execucao: Execucao
    entradas: tuple[ManifestoArquivo, ...] = Field(min_length=1)
    saidas: tuple[ManifestoArquivo, ...] = ()
    commit_git: str | None = None
    dependencias: dict[str, str] = Field(default_factory=dict)


def versoes_dependencias(nomes: Iterable[str] = DEPENDENCIAS_PADRAO) -> dict[str, str]:
    """Versões instaladas; pacotes ausentes aparecem como 'nao-instalado', sem erro."""
    versoes: dict[str, str] = {}
    for nome in nomes:
        try:
            versoes[nome] = metadata.version(nome)
        except metadata.PackageNotFoundError:
            versoes[nome] = "nao-instalado"
    return versoes


def commit_git_atual(pasta: str | Path = ".") -> str | None:
    """Hash do commit atual, ou None fora de um repositório Git."""
    try:
        saida = subprocess.run(
            ["git", "-C", str(pasta), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    commit = saida.stdout.strip()
    return commit or None


def criar_manifesto_execucao(
    execucao: Execucao,
    entradas: Sequence[str | Path],
    saidas: Sequence[str | Path] = (),
    *,
    pasta_git: str | Path = ".",
) -> ManifestoExecucao:
    """Monta o manifesto com hash de cada arquivo, versões e commit do código."""
    if not entradas:
        raise ValueError("Informe ao menos um arquivo de entrada.")
    return ManifestoExecucao(
        execucao=execucao,
        entradas=tuple(criar_manifesto_arquivo(caminho) for caminho in entradas),
        saidas=tuple(criar_manifesto_arquivo(caminho) for caminho in saidas),
        commit_git=commit_git_atual(pasta_git),
        dependencias=versoes_dependencias(),
    )
