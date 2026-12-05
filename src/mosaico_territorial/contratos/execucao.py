"""Contrato mínimo para registrar uma execução analítica."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


class Execucao(BaseModel):
    """Identifica uma execução e registra seu contexto básico."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: UUID = Field(default_factory=uuid4)
    iniciada_em: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    versao_software: str = Field(min_length=1)
    parametros: dict[str, object] = Field(default_factory=dict)
    status: str = Field(default="iniciada", min_length=1)
