"""Contrato para identificação territorial."""

from pydantic import BaseModel, ConfigDict, Field


class Territorio(BaseModel):
    """Identifica uma unidade territorial por código e nível geográfico."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    codigo: str = Field(min_length=1, description="Código territorial oficial.")
    nome: str = Field(min_length=1)
    nivel: str = Field(min_length=1, description="Ex.: municipio, estado ou país.")
    codigo_pai: str | None = Field(default=None, description="Código do território superior.")
    sistema_codigo: str = Field(default="IBGE", min_length=1)
