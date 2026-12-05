"""Períodos de referência de indicadores."""

from __future__ import annotations

import re
from datetime import date, timedelta

from pydantic import BaseModel, ConfigDict, model_validator

_ANO = re.compile(r"^(\d{4})$")
_ANOS = re.compile(r"^(\d{4})\s*[-–]\s*(\d{4})$")
_DATAS = re.compile(r"^(\d{4}-\d{2}-\d{2})\s*/\s*(\d{4}-\d{2}-\d{2})$")


class Periodo(BaseModel):
    """Intervalo fechado de datas, com início e fim inclusos."""

    model_config = ConfigDict(frozen=True)

    inicio: date
    fim: date

    @model_validator(mode="after")
    def _ordem(self) -> Periodo:
        if self.fim < self.inicio:
            raise ValueError("O fim do período não pode ser anterior ao início.")
        return self

    @property
    def dias(self) -> int:
        return (self.fim - self.inicio).days + 1

    @property
    def anos(self) -> float:
        return self.dias / 365.2425

    def sobrepoe(self, outro: Periodo) -> bool:
        return self.inicio <= outro.fim and outro.inicio <= self.fim

    def contem(self, outro: Periodo) -> bool:
        return self.inicio <= outro.inicio and outro.fim <= self.fim

    def interseccao(self, outro: Periodo) -> Periodo | None:
        if not self.sobrepoe(outro):
            return None
        return Periodo(inicio=max(self.inicio, outro.inicio), fim=min(self.fim, outro.fim))

    def adjacente(self, outro: Periodo) -> bool:
        dia = timedelta(days=1)
        return self.fim + dia == outro.inicio or outro.fim + dia == self.inicio

    def rotulo(self) -> str:
        bordas = (self.inicio.month, self.inicio.day, self.fim.month, self.fim.day)
        ano_cheio = bordas == (1, 1, 12, 31)
        if ano_cheio:
            if self.inicio.year == self.fim.year:
                return str(self.inicio.year)
            return f"{self.inicio.year}-{self.fim.year}"
        return f"{self.inicio.isoformat()}/{self.fim.isoformat()}"


def ler_periodo(texto: str) -> Periodo:
    """Lê "2022", "2022-2024" ou "2022-03-01/2022-06-30"."""
    limpo = str(texto).strip()
    if m := _ANO.match(limpo):
        ano = int(m.group(1))
        return Periodo(inicio=date(ano, 1, 1), fim=date(ano, 12, 31))
    if m := _ANOS.match(limpo):
        return Periodo(inicio=date(int(m.group(1)), 1, 1), fim=date(int(m.group(2)), 12, 31))
    if m := _DATAS.match(limpo):
        return Periodo(inicio=date.fromisoformat(m.group(1)), fim=date.fromisoformat(m.group(2)))
    raise ValueError(f"Período não reconhecido: {texto!r}.")
