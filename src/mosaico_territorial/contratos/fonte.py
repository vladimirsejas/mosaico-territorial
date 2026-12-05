"""Contrato para descrição de fontes de dados."""

from pydantic import BaseModel, ConfigDict, Field


class FonteDados(BaseModel):
    """Descreve a origem lógica de um conjunto de dados."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    identificador: str = Field(min_length=1)
    nome: str = Field(min_length=1)
    instituicao: str = Field(min_length=1)
    url: str | None = None
    versao: str | None = None
    data_referencia: str | None = None
