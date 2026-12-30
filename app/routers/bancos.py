from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel

from app.bancos import Banco, obter_banco, pesquisar_bancos, validar_iban

router = APIRouter(prefix="/v1", tags=["bancos e IBAN"])


class FonteBancos(BaseModel):
    entidade: str = "Banco Nacional de Angola (BNA)"
    referencia: str = "Lista de instituições bancárias autorizadas e Aviso n.º 06/2015"
    url: str = "https://www.bna.ao"


class BancoOut(BaseModel):
    codigo: str
    sigla: str
    nome: str
    prefixo_iban: str
    swift: str | None
    fonte: FonteBancos


class ValidacaoIbanOut(BaseModel):
    iban: str
    valido: bool
    motivo: str | None
    codigo_banco: str | None
    codigo_balcao: str | None
    numero_conta: str | None
    banco: BancoOut | None


def _banco_out(banco: Banco) -> BancoOut:
    return BancoOut(
        codigo=banco.codigo,
        sigla=banco.sigla,
        nome=banco.nome,
        prefixo_iban=banco.prefixo_iban,
        swift=banco.swift,
        fonte=FonteBancos(),
    )


@router.get("/bancos", response_model=list[BancoOut])
def listar_bancos(
    q: Annotated[
        str | None,
        Query(min_length=1, description="Pesquisa por nome, sigla ou código BNA."),
    ] = None,
) -> list[BancoOut]:
    """Lista os bancos comerciais autorizados em Angola, com prefixo IBAN e SWIFT."""
    return [_banco_out(b) for b in pesquisar_bancos(q)]


@router.get("/bancos/validar-iban", response_model=ValidacaoIbanOut)
def validar_iban_angola(
    iban: Annotated[str, Query(min_length=2, description="IBAN angolano a validar.")],
) -> ValidacaoIbanOut:
    """Valida um IBAN angolano (25 caracteres, ISO 7064 Mod 97-10) e identifica o banco."""
    resultado = validar_iban(iban)
    return ValidacaoIbanOut(
        iban=resultado.iban,
        valido=resultado.valido,
        motivo=resultado.motivo,
        codigo_banco=resultado.codigo_banco,
        codigo_balcao=resultado.codigo_balcao,
        numero_conta=resultado.numero_conta,
        banco=_banco_out(resultado.banco) if resultado.banco is not None else None,
    )


@router.get("/bancos/{identificador}", response_model=BancoOut)
def obter_banco_por_codigo_ou_sigla(identificador: str) -> BancoOut:
    """Devolve o detalhe de um banco pelo código BNA (ex.: `0040`) ou sigla (ex.: `BAI`)."""
    banco = obter_banco(identificador)
    if banco is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Banco '{identificador}' não encontrado.",
        )
    return _banco_out(banco)
