"""Certificado Territorial: o laudo que acompanha obrigatoriamente um resultado.

O valor diz *quanto*; o certificado diz *quanto confiar*, *por quê* e *como refazer*.
Componentes ainda não avaliados ficam declarados como ``nao_avaliada``: ausência de
avaliação nunca é apresentada como boa qualidade.
"""

from __future__ import annotations

import hashlib
import json
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Adequacao = Literal["A", "B", "C", "D"]
Risco = Literal["baixo", "medio", "alto", "nao_avaliado"]
Estabilidade = Literal["avaliada", "nao_avaliada"]


class CertIncerteza(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    incerteza_padrao: float = Field(ge=0)
    semi_intervalo: float = Field(ge=0)
    nivel_confianca: float = Field(gt=0, lt=1)
    metodo: str = Field(min_length=1)
    contribuicoes: dict[str, float]  # parcela da variância por fonte quantificada
    fontes_nao_quantificadas: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _soma(self) -> Self:
        if self.contribuicoes and abs(sum(self.contribuicoes.values()) - 1.0) > 1e-6:
            raise ValueError("As contribuições devem somar 1.")
        return self


class CertEstabilidade(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    status: Estabilidade
    indice: float | None = Field(default=None, ge=0, le=1)
    metodo: str = ""
    metricas: dict[str, float] = Field(default_factory=dict)
    nota: str = ""

    @model_validator(mode="after")
    def _coerente(self) -> Self:
        if (self.status == "avaliada") != (self.indice is not None):
            raise ValueError("Estabilidade avaliada exige índice; não avaliada não pode tê-lo.")
        return self


class CertCompletude(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    total_obitos: float = Field(ge=0)
    faixas_sem_obitos: int = Field(ge=0)
    faixas_total: int = Field(gt=0)
    menor_celula_publicada: float | None = None
    menor_celula_suprimida: bool = False


class CertPrivacidade(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    risco: Risco
    regra: str = Field(min_length=1)
    limiar_celula: int = Field(gt=0)
    fonte_publica: bool
    celulas_abaixo_limiar: int = Field(ge=0)


class CertProveniencia(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    entradas_sha256: dict[str, str]
    commit_git: str | None = None
    versao_metodo: str = Field(min_length=1)
    malha_territorial: str = Field(min_length=1)
    reexecucao: str = Field(min_length=1)
    ambiente: dict[str, str] = Field(default_factory=dict)


class CertificadoTerritorial(BaseModel):
    """Laudo de um indicador em um território e período."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    versao_esquema: str = "0.1"
    indicador_id: str = Field(min_length=1)
    territorio_codigo: str = Field(min_length=1)
    periodo: str = Field(min_length=1)
    sexo: str | None = None
    valor: float
    unidade: str
    incerteza: CertIncerteza
    estabilidade: CertEstabilidade
    completude: CertCompletude
    privacidade: CertPrivacidade
    proveniencia: CertProveniencia
    adequacao: Adequacao
    adequacao_regra: str = Field(min_length=1)
    componentes_avaliados: tuple[str, ...]

    def identificador(self) -> str:
        """SHA-256 do laudo completo: o mesmo laudo tem sempre o mesmo identificador."""
        conteudo = json.dumps(self.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(conteudo.encode("utf-8")).hexdigest()

    def identificador_cientifico(self) -> str:
        """SHA-256 do conteúdo científico, sem commit, comando nem ambiente.

        Dois laudos com o mesmo identificador científico dizem a mesma coisa sobre o
        indicador, mesmo que tenham sido emitidos em máquinas ou commits diferentes.
        """
        dados = self.model_dump(mode="json")
        for campo in ("commit_git", "reexecucao", "ambiente"):
            dados["proveniencia"].pop(campo, None)
        conteudo = json.dumps(dados, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(conteudo.encode("utf-8")).hexdigest()
