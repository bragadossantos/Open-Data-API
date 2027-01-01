from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.universidades import obter_universidade, pesquisar_universidades

router = APIRouter(prefix="/v1", tags=["universities"])


class UniversitySource(BaseModel):
    entity: str = "MESCTI — Ministério do Ensino Superior, Ciência, Tecnologia e Inovação"
    url: str = "https://mescti.gov.ao"


class UniversityOut(BaseModel):
    acronym: str
    name: str
    ownership: str
    province_code: str
    source: UniversitySource


@router.get("/universities", response_model=list[UniversityOut])
def list_universities(
    ownership: Annotated[
        Literal["public", "private"] | None,
        Query(description="Filtrar por natureza: `public` ou `private`."),
    ] = None,
    province: Annotated[
        str | None, Query(description="Código da província (Lei n.º 8/25, ex.: `LDA`).")
    ] = None,
    q: Annotated[str | None, Query(min_length=1, description="Pesquisa por nome ou sigla.")] = None,
) -> list[UniversityOut]:
    """Lista instituições de ensino superior reconhecidas em Angola (fase 1)."""
    return [
        UniversityOut(
            acronym=u.acronym,
            name=u.name,
            ownership=u.ownership,
            province_code=u.province_code,
            source=UniversitySource(),
        )
        for u in pesquisar_universidades(ownership=ownership, province=province, termo=q)
    ]


@router.get("/universities/{acronym}", response_model=UniversityOut)
def get_university(acronym: str) -> UniversityOut:
    """Devolve o detalhe de uma instituição pela sua sigla (ex.: `UAN`, `UCAN`)."""
    u = obter_universidade(acronym)
    if u is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Instituição '{acronym}' não encontrada.",
        )
    return UniversityOut(
        acronym=u.acronym,
        name=u.name,
        ownership=u.ownership,
        province_code=u.province_code,
        source=UniversitySource(),
    )
