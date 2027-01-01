from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.bancos import Banco, obter_banco, pesquisar_bancos, validar_iban, validar_nba

router = APIRouter(prefix="/v1", tags=["banks and IBAN"])


class BankSource(BaseModel):
    entity: str = "Banco Nacional de Angola (BNA)"
    reference: str = "Lista de instituições bancárias autorizadas e Aviso n.º 06/2015"
    url: str = "https://www.bna.ao"


class BankOut(BaseModel):
    code: str
    acronym: str
    name: str
    iban_prefix: str
    swift: str | None
    source: BankSource


class IbanValidationOut(BaseModel):
    iban: str
    valid: bool
    reason: str | None
    bank_code: str | None
    branch_code: str | None
    account_number: str | None
    bank: BankOut | None


def _bank_out(banco: Banco) -> BankOut:
    return BankOut(
        code=banco.codigo,
        acronym=banco.sigla,
        name=banco.nome,
        iban_prefix=banco.prefixo_iban,
        swift=banco.swift,
        source=BankSource(),
    )


@router.get("/banks", response_model=list[BankOut])
def list_banks(
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por nome, sigla ou código BNA."),
    ] = None,
) -> list[BankOut]:
    """Lista os bancos comerciais autorizados em Angola, com prefixo IBAN e SWIFT."""
    return [_bank_out(b) for b in pesquisar_bancos(q)]


@router.get("/banks/validate-iban", response_model=IbanValidationOut)
def validate_angolan_iban(
    iban: Annotated[str, Query(min_length=2, description="IBAN angolano a validar.")],
) -> IbanValidationOut:
    """Valida um IBAN angolano (25 caracteres, ISO 7064 Mod 97-10) e identifica o banco."""
    resultado = validar_iban(iban)
    return IbanValidationOut(
        iban=resultado.iban,
        valid=resultado.valido,
        reason=resultado.motivo,
        bank_code=resultado.codigo_banco,
        branch_code=resultado.codigo_balcao,
        account_number=resultado.numero_conta,
        bank=_bank_out(resultado.banco) if resultado.banco is not None else None,
    )


@router.get("/banks/validate-nba", response_model=IbanValidationOut)
def validate_angolan_nba(
    nba: Annotated[str, Query(min_length=2, description="NBA/NIB angolano (21 dígitos).")],
) -> IbanValidationOut:
    """Valida um NBA/NIB angolano (21 dígitos) e converte para o IBAN correspondente."""
    resultado = validar_nba(nba)
    return IbanValidationOut(
        iban=resultado.iban,
        valid=resultado.valido,
        reason=resultado.motivo,
        bank_code=resultado.codigo_banco,
        branch_code=resultado.codigo_balcao,
        account_number=resultado.numero_conta,
        bank=_bank_out(resultado.banco) if resultado.banco is not None else None,
    )


@router.get("/banks/{identifier}", response_model=BankOut)
def get_bank(identifier: str) -> BankOut:
    """Devolve o detalhe de um banco pelo código BNA (ex.: `0040`) ou sigla (ex.: `BAI`)."""
    banco = obter_banco(identifier)
    if banco is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Banco '{identifier}' não encontrado.",
        )
    return _bank_out(banco)
