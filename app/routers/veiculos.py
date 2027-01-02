from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.veiculos import pesquisar_codigos_matricula, validar_matricula

router = APIRouter(prefix="/v1/vehicles", tags=["vehicles"])


class PlateCodeOut(BaseModel):
    legacy_code: str
    current_code: str
    province: str
    province_code: str


class PlateValidationOut(BaseModel):
    plate: str
    valid: bool
    verification_scope: str
    format: str | None
    prefix: str | None
    province: str | None
    province_code: str | None
    code_confirmed: bool | None
    reason: str | None


@router.get("/plate-codes", response_model=list[PlateCodeOut])
def list_plate_codes(
    q: Annotated[
        str | None, Query(min_length=1, description="Pesquisa por província ou sigla.")
    ] = None,
) -> list[PlateCodeOut]:
    """Lista as siglas provinciais de matrículas automóveis (Decreto Presidencial n.º 202/16)."""
    return [
        PlateCodeOut(
            legacy_code=c.legacy_code,
            current_code=c.current_code,
            province=c.province,
            province_code=c.province_code,
        )
        for c in pesquisar_codigos_matricula(q)
    ]


@router.get("/validate-plate", response_model=PlateValidationOut)
def validate_plate(
    plate: Annotated[
        str, Query(min_length=4, description="Matrícula angolana (ex.: `LDA-00-00-AA`).")
    ],
) -> PlateValidationOut:
    """Valida a estrutura de uma matrícula angolana (format_only)."""
    r = validar_matricula(plate)
    return PlateValidationOut(
        plate=r.plate,
        valid=r.valid,
        verification_scope=r.verification_scope,
        format=r.format,
        prefix=r.prefix,
        province=r.province,
        province_code=r.province_code,
        code_confirmed=r.code_confirmed,
        reason=r.reason,
    )
