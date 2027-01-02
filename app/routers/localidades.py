from typing import Annotated, Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.localidades import pesquisar_localidades
from app.schemas import Page

router = APIRouter(prefix="/v1", tags=["localities (OpenStreetMap)"])


class OsmSource(BaseModel):
    type: Literal["openstreetmap"] = "openstreetmap"
    attribution: str = "© OpenStreetMap contributors"
    license: str = "ODbL-1.0"
    license_url: str = "https://www.openstreetmap.org/copyright"


class LocalityOut(BaseModel):
    osm_id: str
    name: str
    place_type: str
    province_code: str
    latitude: float
    longitude: float
    source: OsmSource


@router.get("/localities", response_model=Page[LocalityOut])
def list_localities(
    province: Annotated[
        str | None,
        Query(
            description=(
                "Código da província (ex.: `LDA`, `HBO`, `HLA`, `BLA`, `CDA`, `CGO`, `NBE`)."
            )
        ),
    ] = None,
    place_type: Annotated[
        Literal["suburb", "neighbourhood", "quarter", "city_block", "locality", "town", "village"]
        | None,
        Query(
            description=(
                "Filtrar por tipo OSM: `suburb`, `neighbourhood`, `quarter`, "
                "`city_block`, `locality`, `town` ou `village`."
            )
        ),
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por nome do bairro/localidade (sem acentos)."),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=500, description="Número máximo de resultados.")] = 50,
    offset: Annotated[int, Query(ge=0, description="Número de resultados a saltar.")] = 0,
) -> Page[LocalityOut]:
    """Lista bairros e localidades com coordenadas (piloto OpenStreetMap, licença ODbL-1.0)."""
    encontrados = pesquisar_localidades(province=province, place_type=place_type, termo=q)
    fatia = encontrados[offset : offset + limit]
    fonte = OsmSource()
    return Page(
        total=len(encontrados),
        limit=limit,
        offset=offset,
        items=[
            LocalityOut(
                osm_id=loc.osm_id,
                name=loc.name,
                place_type=loc.place_type,
                province_code=loc.province_code,
                latitude=loc.latitude,
                longitude=loc.longitude,
                source=fonte,
            )
            for loc in fatia
        ],
    )
