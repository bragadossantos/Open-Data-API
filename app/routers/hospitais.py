from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.hospitais import obter_hospital, pesquisar_hospitais

router = APIRouter(prefix="/v1", tags=["hospitals"])


class HospitalSource(BaseModel):
    entity: str = "MINSA — Ministério da Saúde"
    url: str = "https://www.minsa.gov.ao"


class HospitalOut(BaseModel):
    id: str
    name: str
    level: str
    specialty: str
    province_code: str
    source: HospitalSource


@router.get("/hospitals", response_model=list[HospitalOut])
def list_hospitals(
    level: Annotated[
        Literal["tertiary", "general", "specialized"] | None,
        Query(description="Filtrar por nível: `tertiary`, `general` ou `specialized`."),
    ] = None,
    province: Annotated[
        str | None, Query(description="Código da província (Lei n.º 8/25, ex.: `LDA`).")
    ] = None,
    q: Annotated[
        str | None, Query(min_length=1, description="Pesquisa por nome ou especialidade.")
    ] = None,
) -> list[HospitalOut]:
    """Lista hospitais públicos de referência em Angola (dados estritamente institucionais)."""
    return [
        HospitalOut(
            id=h.id,
            name=h.name,
            level=h.level,
            specialty=h.specialty,
            province_code=h.province_code,
            source=HospitalSource(),
        )
        for h in pesquisar_hospitais(level=level, province=province, termo=q)
    ]


@router.get("/hospitals/{hospital_id}", response_model=HospitalOut)
def get_hospital(hospital_id: str) -> HospitalOut:
    """Devolve o detalhe de um hospital de referência pelo seu identificador."""
    h = obter_hospital(hospital_id)
    if h is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Hospital '{hospital_id}' não encontrado.",
        )
    return HospitalOut(
        id=h.id,
        name=h.name,
        level=h.level,
        specialty=h.specialty,
        province_code=h.province_code,
        source=HospitalSource(),
    )
