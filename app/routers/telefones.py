from enum import StrEnum
from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.telefones import (
    PrefixoTelefone,
    TipoPrefixo,
    pesquisar_prefixos,
    validar_telefone,
)

router = APIRouter(prefix="/v1", tags=["phones"])


class PhonePrefixType(StrEnum):
    FIXED = "fixed"
    MOBILE = "mobile"


_TIPO_PREFIXO_PARA_EN: dict[TipoPrefixo, PhonePrefixType] = {
    TipoPrefixo.FIXO: PhonePrefixType.FIXED,
    TipoPrefixo.MOVEL: PhonePrefixType.MOBILE,
}
_TIPO_PREFIXO_PARA_PT: dict[PhonePrefixType, TipoPrefixo] = {
    PhonePrefixType.FIXED: TipoPrefixo.FIXO,
    PhonePrefixType.MOBILE: TipoPrefixo.MOVEL,
}
_TIPO_VALIDACAO_PARA_EN: dict[str, str] = {
    "fixo": "fixed",
    "movel": "mobile",
    "curto": "short",
    "fixo_nao_geografico": "non_geographic_fixed",
    "especial": "special",
}


class PhoneSource(BaseModel):
    entity: str = "Instituto Angolano das Comunicações (INACOM)"
    reference: str = "Plano Nacional de Numeração (PNN)"
    url: str = "https://www.inacom.gov.ao"


class PhonePrefixOut(BaseModel):
    prefix: str
    type: PhonePrefixType
    description: str
    operator_or_province: str
    source: PhoneSource


class PhoneValidationOut(BaseModel):
    normalized_number: str
    valid: bool
    reason: str | None
    type: str | None
    prefix: str | None
    operator_or_province: str | None


def _prefix_out(item: PrefixoTelefone) -> PhonePrefixOut:
    return PhonePrefixOut(
        prefix=item.prefixo,
        type=_TIPO_PREFIXO_PARA_EN[item.tipo],
        description=item.descricao,
        operator_or_province=item.operadora_ou_provincia,
        source=PhoneSource(),
    )


@router.get("/phones/prefixes", response_model=list[PhonePrefixOut])
def list_prefixes(
    type: Annotated[
        PhonePrefixType | None,
        Query(description="Filtrar por tipo: `fixed` ou `mobile`."),
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por prefixo, província ou operadora."),
    ] = None,
) -> list[PhonePrefixOut]:
    """Lista os prefixos telefónicos de Angola (Plano Nacional de Numeração)."""
    tipo_pt = _TIPO_PREFIXO_PARA_PT[type] if type is not None else None
    return [_prefix_out(p) for p in pesquisar_prefixos(tipo=tipo_pt, termo=q)]


@router.get("/phones/validate", response_model=PhoneValidationOut)
def validate_number(
    number: Annotated[
        str,
        Query(min_length=3, description="Número telefónico angolano (ex.: `+244 923 000 000`)."),
    ],
) -> PhoneValidationOut:
    """Valida e classifica um número telefónico de Angola (+244, 9 dígitos E.164)."""
    resultado = validar_telefone(number)
    return PhoneValidationOut(
        normalized_number=resultado.numero_normalizado,
        valid=resultado.valido,
        reason=resultado.motivo,
        type=_TIPO_VALIDACAO_PARA_EN.get(resultado.tipo, resultado.tipo)
        if resultado.tipo is not None
        else None,
        prefix=resultado.prefixo,
        operator_or_province=resultado.operadora_ou_provincia,
    )
