from datetime import date
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status
from pydantic import BaseModel

from app.feriados import PRIMEIRO_ANO, Tipo, dias_do_ano

router = APIRouter(prefix="/v1", tags=["feriados"])

_DIAS_SEMANA = (
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo",
)


class FonteFeriados(BaseModel):
    diploma: str = "Lei n.º 11/18, de 28 de Setembro"
    diario_da_republica: str = "I Série, n.º 147"
    paginas: str = "4659-4660"


class DiaOut(BaseModel):
    data: date
    nome: str
    tipo: Tipo
    dia_semana: str


class FeriadosAnoOut(BaseModel):
    ano: int
    fonte: FonteFeriados
    dias: list[DiaOut]


TipoFiltroDep = Annotated[
    Tipo | None,
    Query(description="Filtrar por tipo: `feriado`, `ponte` ou `celebracao`."),
]


def _resposta_ano(ano: int, tipo: Tipo | None) -> FeriadosAnoOut:
    try:
        dias = dias_do_ano(ano)
    except ValueError as erro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(erro),
        ) from erro
    if tipo is not None:
        dias = [d for d in dias if d.tipo is tipo]
    return FeriadosAnoOut(
        ano=ano,
        fonte=FonteFeriados(),
        dias=[
            DiaOut(
                data=d.data,
                nome=d.nome,
                tipo=d.tipo,
                dia_semana=_DIAS_SEMANA[d.data.weekday()],
            )
            for d in dias
        ],
    )


@router.get("/feriados", response_model=FeriadosAnoOut)
def listar_feriados(
    ano: Annotated[
        int | None,
        Query(
            ge=PRIMEIRO_ANO,
            le=2100,
            description="Ano pretendido (por defeito, o ano actual).",
        ),
    ] = None,
    tipo: TipoFiltroDep = None,
) -> FeriadosAnoOut:
    """Lista os feriados, pontes e datas de celebração nacional de um ano."""
    return _resposta_ano(ano if ano is not None else date.today().year, tipo)


@router.get("/feriados/{ano}", response_model=FeriadosAnoOut)
def listar_feriados_do_ano(
    ano: Annotated[
        int,
        Path(
            ge=PRIMEIRO_ANO,
            le=2100,
            description=f"Ano pretendido (a partir de {PRIMEIRO_ANO}).",
        ),
    ],
    tipo: TipoFiltroDep = None,
) -> FeriadosAnoOut:
    """Lista os feriados, pontes e datas de celebração nacional do ano indicado."""
    return _resposta_ano(ano, tipo)
