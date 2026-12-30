from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.telefones import (
    PrefixoTelefone,
    TipoPrefixo,
    pesquisar_prefixos,
    validar_telefone,
)

router = APIRouter(prefix="/v1", tags=["telefones"])


class FonteTelefones(BaseModel):
    entidade: str = "Instituto Angolano das Comunicações (INACOM)"
    referencia: str = "Plano Nacional de Numeração (PNN)"
    url: str = "https://www.inacom.gov.ao"


class PrefixoTelefoneOut(BaseModel):
    prefixo: str
    tipo: TipoPrefixo
    descricao: str
    operadora_ou_provincia: str
    fonte: FonteTelefones


class ValidacaoTelefoneOut(BaseModel):
    numero_normalizado: str
    valido: bool
    motivo: str | None
    tipo: str | None
    prefixo: str | None
    operadora_ou_provincia: str | None


def _prefixo_out(item: PrefixoTelefone) -> PrefixoTelefoneOut:
    return PrefixoTelefoneOut(
        prefixo=item.prefixo,
        tipo=item.tipo,
        descricao=item.descricao,
        operadora_ou_provincia=item.operadora_ou_provincia,
        fonte=FonteTelefones(),
    )


@router.get("/telefones/prefixos", response_model=list[PrefixoTelefoneOut])
def listar_prefixos(
    tipo: Annotated[
        TipoPrefixo | None,
        Query(description="Filtrar por tipo: `fixo` ou `movel`."),
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por prefixo, província ou operadora."),
    ] = None,
) -> list[PrefixoTelefoneOut]:
    """Lista os prefixos telefónicos de Angola (Plano Nacional de Numeração)."""
    return [_prefixo_out(p) for p in pesquisar_prefixos(tipo=tipo, termo=q)]


@router.get("/telefones/validar", response_model=ValidacaoTelefoneOut)
def validar_numero(
    numero: Annotated[
        str,
        Query(min_length=3, description="Número telefónico angolano (ex.: `+244 923 000 000`)."),
    ],
) -> ValidacaoTelefoneOut:
    """Valida e classifica um número telefónico de Angola (+244, 9 dígitos E.164)."""
    resultado = validar_telefone(numero)
    return ValidacaoTelefoneOut(
        numero_normalizado=resultado.numero_normalizado,
        valido=resultado.valido,
        motivo=resultado.motivo,
        tipo=resultado.tipo,
        prefixo=resultado.prefixo,
        operadora_ou_provincia=resultado.operadora_ou_provincia,
    )
