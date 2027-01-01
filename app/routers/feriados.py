from datetime import date, timedelta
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


class WorkingDayOut(BaseModel):
    date: date
    is_working_day: bool
    weekday: str
    reason: str | None
    holiday: HolidayDayOut | None


class WorkingDaysSummaryOut(BaseModel):
    start: date
    end: date
    total_days: int
    working_days: int
    weekends: int
    holidays: int
    bridges: int
    source: HolidaySource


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


@router.get("/holidays/is-working-day", response_model=WorkingDayOut)
def is_working_day(
    date_value: Annotated[
        date,
        Query(alias="date", description="Data a verificar (YYYY-MM-DD, a partir de 2019)."),
    ],
) -> WorkingDayOut:
    """Indica se uma data é dia útil em Angola (desconta fins de semana, feriados e pontes)."""
    if date_value.year < PRIMEIRO_ANO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Só há regras a partir de {PRIMEIRO_ANO}.",
        )
    weekday = _DIAS_SEMANA[date_value.weekday()]
    nao_uteis = {
        d.data: d for d in dias_do_ano(date_value.year) if d.tipo in (Tipo.FERIADO, Tipo.PONTE)
    }
    if date_value in nao_uteis:
        d = nao_uteis[date_value]
        tipo_en = _TIPO_PARA_EN[d.tipo]
        return WorkingDayOut(
            date=date_value,
            is_working_day=False,
            weekday=weekday,
            reason=tipo_en.value,
            holiday=HolidayDayOut(date=d.data, name=d.nome, type=tipo_en, weekday=weekday),
        )
    if date_value.weekday() >= 5:
        return WorkingDayOut(
            date=date_value,
            is_working_day=False,
            weekday=weekday,
            reason="weekend",
            holiday=None,
        )
    return WorkingDayOut(
        date=date_value,
        is_working_day=True,
        weekday=weekday,
        reason=None,
        holiday=None,
    )


@router.get("/holidays/working-days", response_model=WorkingDaysSummaryOut)
def count_working_days(
    start: Annotated[date, Query(description="Data inicial (YYYY-MM-DD, >= 2019-01-01).")],
    end: Annotated[date, Query(description="Data final inclusiva (YYYY-MM-DD).")],
) -> WorkingDaysSummaryOut:
    """Conta dias úteis, fins de semana, feriados e pontes entre duas datas."""
    if start.year < PRIMEIRO_ANO or end.year < PRIMEIRO_ANO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Só há regras a partir de {PRIMEIRO_ANO}.",
        )
    if end < start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A data final não pode ser anterior à data inicial.",
        )
    if (end - start).days > 1826:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="O intervalo máximo permitido é de 5 anos (1826 dias).",
        )
    mapa = {}
    for ano in range(start.year, end.year + 1):
        for d in dias_do_ano(ano):
            if d.tipo in (Tipo.FERIADO, Tipo.PONTE):
                mapa[d.data] = d.tipo
    total = (end - start).days + 1
    working = weekends = holidays = bridges = 0
    atual = start
    while atual <= end:
        tipo_dia = mapa.get(atual)
        if tipo_dia is Tipo.FERIADO:
            holidays += 1
        elif tipo_dia is Tipo.PONTE:
            bridges += 1
        elif atual.weekday() >= 5:
            weekends += 1
        else:
            working += 1
        atual += timedelta(days=1)
    return WorkingDaysSummaryOut(
        start=start,
        end=end,
        total_days=total,
        working_days=working,
        weekends=weekends,
        holidays=holidays,
        bridges=bridges,
        source=HolidaySource(),
    )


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
