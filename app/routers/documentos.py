from typing import Annotated, Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.documentos import validar_bi, validar_nif, validar_passaporte

router = APIRouter(prefix="/v1/documents", tags=["documents (format validation)"])


class DocumentSource(BaseModel):
    reference: str
    note: str = (
        "Validação apenas estrutural (format_only), sem consulta a bases do Estado "
        "nem armazenamento de dados pessoais (Lei n.º 22/11)."
    )


class BiValidationOut(BaseModel):
    number: str
    valid: bool
    verification_scope: Literal["format_only"] = "format_only"
    reason: str | None
    serial_number: str | None
    province_code: str | None
    province_name: str | None
    province_code_confirmed: bool | None
    registry_office_code: str | None
    source: DocumentSource


class NifValidationOut(BaseModel):
    nif: str
    valid: bool
    verification_scope: Literal["format_only"] = "format_only"
    type: str | None
    reason: str | None
    province_code: str | None
    province_name: str | None
    province_code_confirmed: bool | None
    source: DocumentSource


class MrzValidationOut(BaseModel):
    valid: bool
    issuing_country: str | None
    document_number_check_valid: bool | None
    birth_date_check_valid: bool | None
    expiry_date_check_valid: bool | None
    composite_check_valid: bool | None
    reason: str | None


class PassportValidationOut(BaseModel):
    number: str
    valid: bool
    verification_scope: Literal["format_only"] = "format_only"
    reason: str | None
    mrz: MrzValidationOut | None
    source: DocumentSource


@router.get("/validate-bi", response_model=BiValidationOut)
def validate_bi(
    number: Annotated[
        str, Query(min_length=2, description="Número do Bilhete de Identidade (14 caracteres).")
    ],
) -> BiValidationOut:
    """Valida a estrutura do Bilhete de Identidade angolano (format_only)."""
    r = validar_bi(number)
    return BiValidationOut(
        number=r.number,
        valid=r.valid,
        reason=r.reason,
        serial_number=r.serial_number,
        province_code=r.province_code,
        province_name=r.province_name,
        province_code_confirmed=r.province_code_confirmed,
        registry_office_code=r.registry_office_code,
        source=DocumentSource(reference="MINJUSDH / DNIRN — estrutura de 14 caracteres do BI"),
    )


@router.get("/validate-nif", response_model=NifValidationOut)
def validate_nif(
    nif: Annotated[
        str, Query(min_length=2, description="NIF angolano (10 dígitos empresa ou 14 singular).")
    ],
) -> NifValidationOut:
    """Valida a estrutura do NIF angolano (empresa ou singular, format_only)."""
    r = validar_nif(nif)
    return NifValidationOut(
        nif=r.nif,
        valid=r.valid,
        type=r.type,
        reason=r.reason,
        province_code=r.province_code,
        province_name=r.province_name,
        province_code_confirmed=r.province_code_confirmed,
        source=DocumentSource(
            reference="AGT — Decreto Presidencial n.º 245/21 (revogou DE 366/17)"
        ),
    )


@router.get("/validate-passport", response_model=PassportValidationOut)
def validate_passport(
    number: Annotated[
        str, Query(min_length=2, description="Número do passaporte angolano (ex.: N0000000).")
    ],
    mrz_line1: Annotated[str | None, Query(description="Linha 1 da MRZ (44 caracteres).")] = None,
    mrz_line2: Annotated[str | None, Query(description="Linha 2 da MRZ (44 caracteres).")] = None,
) -> PassportValidationOut:
    """Valida o formato do passaporte angolano e, opcionalmente, a MRZ (ICAO Doc 9303)."""
    r = validar_passaporte(number, mrz_line1=mrz_line1, mrz_line2=mrz_line2)
    mrz_out = (
        MrzValidationOut(
            valid=r.mrz.valid,
            issuing_country=r.mrz.issuing_country,
            document_number_check_valid=r.mrz.document_number_check_valid,
            birth_date_check_valid=r.mrz.birth_date_check_valid,
            expiry_date_check_valid=r.mrz.expiry_date_check_valid,
            composite_check_valid=r.mrz.composite_check_valid,
            reason=r.mrz.reason,
        )
        if r.mrz is not None
        else None
    )
    return PassportValidationOut(
        number=r.number,
        valid=r.valid,
        reason=r.reason,
        mrz=mrz_out,
        source=DocumentSource(reference="SME / ICAO Doc 9303 (TD3)"),
    )
