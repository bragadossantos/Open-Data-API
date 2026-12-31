from datetime import date
from enum import StrEnum
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status
from pydantic import BaseModel

from app.feriados import PRIMEIRO_ANO, Tipo, dias_do_ano

router = APIRouter(prefix="/v1", tags=["holidays"])

_DIAS_SEMANA = (
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
)


class HolidayType(StrEnum):
    HOLIDAY = "holiday"
    BRIDGE = "bridge"
    OBSERVANCE = "observance"


_TIPO_PARA_EN: dict[Tipo, HolidayType] = {
    Tipo.FERIADO: HolidayType.HOLIDAY,
    Tipo.PONTE: HolidayType.BRIDGE,
    Tipo.CELEBRACAO: HolidayType.OBSERVANCE,
}


class HolidaySource(BaseModel):
    act: str = "Lei n.º 11/18, de 28 de Setembro"
    official_gazette: str = "I Série, n.º 147"
    pages: str = "4659-4660"


class HolidayDayOut(BaseModel):
    date: date
    name: str
    type: HolidayType
    weekday: str


class HolidaysYearOut(BaseModel):
    year: int
    source: HolidaySource
    days: list[HolidayDayOut]


TypeFilterDep = Annotated[
    HolidayType | None,
    Query(description="Filtrar por tipo: `holiday`, `bridge` ou `observance`."),
]


def _year_response(year: int, holiday_type: HolidayType | None) -> HolidaysYearOut:
    try:
        dias = dias_do_ano(year)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(erro),
        ) from erro
    itens = [
        HolidayDayOut(
            date=d.data,
            name=d.nome,
            type=_TIPO_PARA_EN[d.tipo],
            weekday=_DIAS_SEMANA[d.data.weekday()],
        )
        for d in dias
    ]
    if holiday_type is not None:
        itens = [item for item in itens if item.type is holiday_type]
    return HolidaysYearOut(year=year, source=HolidaySource(), days=itens)


@router.get("/holidays", response_model=HolidaysYearOut)
def list_holidays(
    year: Annotated[
        int | None,
        Query(
            ge=PRIMEIRO_ANO,
            le=2100,
            description="Ano pretendido (por defeito, o ano actual).",
        ),
    ] = None,
    type: TypeFilterDep = None,
) -> HolidaysYearOut:
    """Lista os feriados, pontes e datas de celebração nacional de um ano."""
    return _year_response(year if year is not None else date.today().year, type)


@router.get("/holidays/{year}", response_model=HolidaysYearOut)
def list_holidays_by_year(
    year: Annotated[
        int,
        Path(
            ge=PRIMEIRO_ANO,
            le=2100,
            description=f"Ano pretendido (a partir de {PRIMEIRO_ANO}).",
        ),
    ],
    type: TypeFilterDep = None,
) -> HolidaysYearOut:
    """Lista os feriados, pontes e datas de celebração nacional do ano indicado."""
    return _year_response(year, type)
