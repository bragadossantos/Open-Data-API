from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.referencias import Aeroporto, obter_aeroporto, pesquisar_aeroportos

router = APIRouter(prefix="/v1", tags=["country and airports"])


class CurrencyOut(BaseModel):
    code: str = "AOA"
    numeric_code: str = "973"
    symbol: str = "Kz"
    name: str = "Kwanza angolano"


class TimezoneOut(BaseModel):
    iana: str = "Africa/Luanda"
    utc_offset: str = "+01:00"
    observes_dst: bool = False


class CountryOut(BaseModel):
    name: str = "República de Angola"
    iso_alpha2: str = "AO"
    iso_alpha3: str = "AGO"
    iso_numeric: str = "024"
    calling_code: str = "+244"
    tld: str = ".ao"
    capital: str = "Luanda"
    official_language: str = "pt-AO"
    currency: CurrencyOut
    timezone: TimezoneOut


class AirportOut(BaseModel):
    iata: str
    icao: str
    name: str
    city: str
    province_code: str
    latitude: float
    longitude: float


def _airport_out(a: Aeroporto) -> AirportOut:
    return AirportOut(
        iata=a.iata,
        icao=a.icao,
        name=a.name,
        city=a.city,
        province_code=a.province_code,
        latitude=a.latitude,
        longitude=a.longitude,
    )


@router.get("/country", response_model=CountryOut)
def get_country_info() -> CountryOut:
    """Devolve códigos ISO, moeda, fuso horário, indicativo e dados gerais de Angola."""
    return CountryOut(currency=CurrencyOut(), timezone=TimezoneOut())


@router.get("/airports", response_model=list[AirportOut])
def list_airports(
    province: Annotated[
        str | None,
        Query(description="Código da província (Lei n.º 8/25, ex.: `LDA`, `IBE`, `HLA`)."),
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por nome, cidade, IATA ou ICAO."),
    ] = None,
) -> list[AirportOut]:
    """Lista os principais aeroportos comerciais de Angola."""
    return [_airport_out(a) for a in pesquisar_aeroportos(province=province, termo=q)]


@router.get("/airports/{code}", response_model=AirportOut)
def get_airport(code: str) -> AirportOut:
    """Devolve o detalhe de um aeroporto pelo código IATA (ex.: `LAD`) ou ICAO (ex.: `FNLU`)."""
    aeroporto = obter_aeroporto(code)
    if aeroporto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aeroporto '{code}' não encontrado.",
        )
    return _airport_out(aeroporto)
