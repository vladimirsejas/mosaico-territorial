"""Contrato para definição de indicadores."""

from pydantic import BaseModel, ConfigDict, Field


class Indicador(BaseModel):
    """Define um indicador sem confundir sua definição com seus resultados."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    identificador: str = Field(min_length=1)
    nome: str = Field(min_length=1)
    descricao: str = Field(min_length=1)
    unidade: str = Field(min_length=1)
    metodo: str = Field(min_length=1)
    versao_metodo: str = Field(min_length=1)
