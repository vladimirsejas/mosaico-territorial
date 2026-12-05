"""Manifesto mínimo de proveniência para arquivos de entrada."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from mosaico_territorial import __version__


class ManifestoArquivo(BaseModel):
    """Registra identidade e integridade de um arquivo utilizado."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    nome_arquivo: str = Field(min_length=1)
    caminho_relativo: str | None = None
    tamanho_bytes: int = Field(ge=0)
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    registrado_em: datetime
    versao_software: str


def calcular_sha256(caminho: str | Path, tamanho_bloco: int = 1024 * 1024) -> str:
    """Calcula SHA-256 lendo o arquivo em blocos, sem carregá-lo inteiro."""
    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {arquivo}")
    if tamanho_bloco <= 0:
        raise ValueError("O tamanho do bloco deve ser positivo.")

    digest = hashlib.sha256()
    with arquivo.open("rb") as stream:
        for bloco in iter(lambda: stream.read(tamanho_bloco), b""):
            digest.update(bloco)

    return digest.hexdigest()


def criar_manifesto_arquivo(
    caminho: str | Path,
    *,
    caminho_relativo: str | None = None,
) -> ManifestoArquivo:
    """Cria manifesto de integridade sem copiar nem modificar o arquivo."""
    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {arquivo}")

    return ManifestoArquivo(
        nome_arquivo=arquivo.name,
        caminho_relativo=caminho_relativo,
        tamanho_bytes=arquivo.stat().st_size,
        sha256=calcular_sha256(arquivo),
        registrado_em=datetime.now(UTC),
        versao_software=__version__,
    )
