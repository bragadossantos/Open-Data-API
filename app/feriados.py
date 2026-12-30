"""Feriados, pontes e datas de celebração nacional (Lei n.º 11/18)."""

import csv
from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum
from pathlib import Path

PRIMEIRO_ANO = 2019
_REGRAS = Path(__file__).parent.parent / "data" / "feriados.csv"
_TERCA, _QUINTA = 1, 3


class Tipo(StrEnum):
    FERIADO = "feriado"
    PONTE = "ponte"
    CELEBRACAO = "celebracao"


@dataclass(frozen=True, order=True)
class Dia:
    data: date
    nome: str
    tipo: Tipo


def pascoa(ano: int) -> date:
    """Domingo de Páscoa no calendário gregoriano (algoritmo de Meeus)."""
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    j = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * j) // 451
    mes, dia = divmod(h + j - 7 * m + 114, 31)
    return date(ano, mes, dia + 1)


def _datas_da_lei(ano: int) -> list[Dia]:
    domingo_de_pascoa = pascoa(ano)
    with _REGRAS.open(encoding="utf-8", newline="") as ficheiro:
        return [
            Dia(
                data=domingo_de_pascoa + timedelta(days=int(regra["dias_desde_pascoa"]))
                if regra["dias_desde_pascoa"]
                else date(ano, int(regra["mes"]), int(regra["dia"])),
                nome=regra["nome"],
                tipo=Tipo(regra["tipo"]),
            )
            for regra in csv.DictReader(ficheiro)
        ]


def _data_da_ponte(feriado: date) -> date | None:
    if feriado.weekday() == _TERCA:
        return feriado - timedelta(days=1)
    if feriado.weekday() == _QUINTA:
        return feriado + timedelta(days=1)
    return None


def dias_do_ano(ano: int) -> list[Dia]:
    """Feriados, pontes e datas de celebração de um ano, por ordem de data."""
    if ano < PRIMEIRO_ANO:
        raise ValueError(f"Só há regras a partir de {PRIMEIRO_ANO}.")

    dias = _datas_da_lei(ano)
    # O ano seguinte entra porque a ponte do 1 de Janeiro pode cair a 31 de Dezembro.
    feriados = [d for d in dias + _datas_da_lei(ano + 1) if d.tipo is Tipo.FERIADO]
    datas_feriado = {d.data for d in feriados}
    for feriado in feriados:
        ponte = _data_da_ponte(feriado.data)
        if ponte and ponte.year == ano and ponte not in datas_feriado:
            dias.append(Dia(ponte, f"{feriado.nome} (ponte)", Tipo.PONTE))
    return sorted(dias)
