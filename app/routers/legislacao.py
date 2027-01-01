from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.legislacao import Diploma, obter_diploma, pesquisar_legislacao

router = APIRouter(prefix="/v1", tags=["legislation"])


class RelationsOut(BaseModel):
    amends: list[str]
    repeals: list[str]
    references: list[str]


class LegislationOut(BaseModel):
    id: str
    kind: str
    number: str
    date: str | None
    official_gazette: str | None
    topic: str
    status: str
    subject: str
    relations: RelationsOut


def _to_out(d: Diploma) -> LegislationOut:
    return LegislationOut(
        id=d.id,
        kind=d.kind,
        number=d.number,
        date=d.date,
        official_gazette=d.official_gazette,
        topic=d.topic,
        status=d.status,
        subject=d.subject,
        relations=RelationsOut(
            amends=list(d.amends),
            repeals=list(d.repeals),
            references=list(d.references),
        ),
    )


@router.get("/legislation", response_model=list[LegislationOut])
def list_legislation(
    topic: Annotated[
        str | None,
        Query(
            description=(
                "Filtrar por área (`holidays`, `administrative_division`, `tax`, "
                "`banking`, `data_protection`)."
            )
        ),
    ] = None,
    status_filter: Annotated[
        Literal["active", "repealed"] | None,
        Query(alias="status", description="Filtrar por estado: `active` ou `repealed`."),
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por assunto, número ou ID."),
    ] = None,
) -> list[LegislationOut]:
    """Lista diplomas legais de referência e as relações entre eles."""
    return [_to_out(d) for d in pesquisar_legislacao(topic=topic, status=status_filter, termo=q)]


@router.get("/legislation/{diploma_id}", response_model=LegislationOut)
def get_legislation(diploma_id: str) -> LegislationOut:
    """Devolve o detalhe de um diploma pelo seu identificador (ex.: `lei-11-18`, `dp-245-21`)."""
    diploma = obter_diploma(diploma_id)
    if diploma is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Diploma '{diploma_id}' não encontrado.",
        )
    return _to_out(diploma)
