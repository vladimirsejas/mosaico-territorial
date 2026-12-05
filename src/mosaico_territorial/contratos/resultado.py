"""Contrato comum de resultado: o valor de um indicador em um território e período.

É a peça que permite comparar resultados de métodos e domínios diferentes sem
perder sua natureza, incerteza e origem. Um resultado sem território, período,
unidade, método e fonte não é válido.
"""

from datetime import date
from math import isfinite
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Natureza = Literal["observado", "estimado", "inferido"]


class Resultado(BaseModel):
    """Valor de um indicador, com incerteza, denominador e regra de supressão.

    natureza:
        observado = contagem ou medida direta de uma fonte;
        estimado  = calculado por método estatístico, com incerteza declarada;
        inferido  = derivado por suposição ou cruzamento; nunca deve ser
                    apresentado como observado.
    suprimido:
        quando verdadeiro, o valor e os limites ficam ausentes (por exemplo,
        por privacidade ou por denominador insuficiente) e o motivo é informado.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    indicador_id: str = Field(min_length=1)
    territorio_codigo: str = Field(min_length=1)
    nivel_geografico: str = Field(min_length=1)
    periodo_inicio: date
    periodo_fim: date
    sexo: str | None = None
    valor: float | None = None
    unidade: str = Field(min_length=1)
    natureza: Natureza
    denominador: float | None = None
    limite_inferior: float | None = None
    limite_superior: float | None = None
    suprimido: bool = False
    motivo_supressao: str | None = None
    fontes: tuple[str, ...] = Field(min_length=1)
    metodo: str = Field(min_length=1)
    versao_metodo: str = Field(min_length=1)

    @model_validator(mode="after")
    def _validar(self) -> Self:
        if self.periodo_fim < self.periodo_inicio:
            raise ValueError("periodo_fim não pode ser anterior a periodo_inicio.")
        if any(not fonte.strip() for fonte in self.fontes):
            raise ValueError("Todas as fontes devem ter identificação.")

        numeros = (self.valor, self.denominador, self.limite_inferior, self.limite_superior)
        if any(n is not None and not isfinite(n) for n in numeros):
            raise ValueError("Valores numéricos devem ser finitos.")

        if self.suprimido:
            if any(n is not None for n in (self.valor, self.limite_inferior, self.limite_superior)):
                raise ValueError("Resultado suprimido não pode conter valor nem limites.")
            if not self.motivo_supressao:
                raise ValueError("Resultado suprimido deve informar o motivo.")
            return self

        if self.motivo_supressao:
            raise ValueError("Motivo de supressão só é permitido em resultado suprimido.")
        if self.valor is None:
            raise ValueError("Resultado não suprimido exige valor.")
        if self.denominador is not None and self.denominador <= 0:
            raise ValueError("Denominador deve ser positivo; use supressão quando for inválido.")

        tem_inferior = self.limite_inferior is not None
        tem_superior = self.limite_superior is not None
        if tem_inferior != tem_superior:
            raise ValueError("Informe os dois limites da incerteza ou nenhum.")
        if tem_inferior and tem_superior:
            if not (self.limite_inferior <= self.valor <= self.limite_superior):
                raise ValueError("O valor deve estar entre os limites inferior e superior.")
        elif self.natureza == "estimado":
            raise ValueError("Resultado estimado exige limites de incerteza.")
        return self
