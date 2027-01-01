"""Bancos comerciais licenciados e validação de IBAN em Angola (BNA)."""

import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "bancos.csv"
_TAMANHO_IBAN = 25


@dataclass(frozen=True)
class Banco:
    codigo: str
    sigla: str
    nome: str
    prefixo_iban: str
    swift: str | None


@dataclass(frozen=True)
class ResultadoIban:
    iban: str
    valido: bool
    motivo: str | None
    codigo_banco: str | None
    codigo_balcao: str | None
    numero_conta: str | None
    banco: Banco | None


@lru_cache
def listar_todos_bancos() -> tuple[Banco, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            Banco(
                codigo=linha["codigo"],
                sigla=linha["sigla"],
                nome=linha["nome"],
                prefixo_iban=linha["prefixo_iban"],
                swift=linha["swift"] or None,
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_bancos(termo: str | None = None) -> list[Banco]:
    bancos = list(listar_todos_bancos())
    if not termo:
        return bancos
    t = normalizar(termo)
    return [
        b for b in bancos if t in normalizar(b.nome) or t in normalizar(b.sigla) or t in b.codigo
    ]


def obter_banco(identificador: str) -> Banco | None:
    chave = identificador.strip().upper()
    for banco in listar_todos_bancos():
        if banco.codigo == chave or banco.sigla.upper() == chave:
            return banco
    return None


def _mod97_valido(iban: str) -> bool:
    reorganizado = iban[4:] + iban[:4]
    numerico = "".join(str(ord(c) - 55) if c.isalpha() else c for c in reorganizado)
    resto = 0
    for ch in numerico:
        resto = (resto * 10 + int(ch)) % 97
    return resto == 1


def validar_iban(iban_bruto: str) -> ResultadoIban:
    """Valida um IBAN angolano segundo a estrutura de 25 caracteres e ISO 7064 Mod 97-10."""
    iban = re.sub(r"[\s.-]+", "", iban_bruto).upper()
    if not iban.startswith("AO"):
        return ResultadoIban(iban, False, "IBAN deve começar por 'AO'.", None, None, None, None)
    if len(iban) != _TAMANHO_IBAN:
        return ResultadoIban(
            iban,
            False,
            f"IBAN angolano deve ter {_TAMANHO_IBAN} caracteres (recebeu {len(iban)}).",
            None,
            None,
            None,
            None,
        )
    if not iban[2:].isdigit():
        return ResultadoIban(
            iban, False, "Os últimos 23 caracteres devem ser dígitos.", None, None, None, None
        )
    codigo_banco = iban[4:8]
    codigo_balcao = iban[8:12]
    numero_conta = iban[12:25]
    banco = obter_banco(codigo_banco)
    if not _mod97_valido(iban):
        return ResultadoIban(
            iban,
            False,
            "Dígitos de controlo inválidos (falha na verificação Mod 97-10).",
            codigo_banco,
            codigo_balcao,
            numero_conta,
            banco,
        )
    return ResultadoIban(iban, True, None, codigo_banco, codigo_balcao, numero_conta, banco)


def _calcular_digitos_iban_ao(nba: str) -> str:
    reorganizado = nba + "AO00"
    numerico = "".join(str(ord(c) - 55) if c.isalpha() else c for c in reorganizado)
    resto = 0
    for ch in numerico:
        resto = (resto * 10 + int(ch)) % 97
    return f"{98 - resto:02d}"


def validar_nba(nba_bruto: str) -> ResultadoIban:
    """Valida um NBA/NIB angolano (21 dígitos) e converte para IBAN (25 caracteres)."""
    nba = re.sub(r"[\s.-]+", "", nba_bruto)
    if len(nba) != 21 or not nba.isdigit():
        return ResultadoIban(
            nba,
            False,
            f"NBA angolano deve ter exactamente 21 dígitos numéricos (recebeu {len(nba)}).",
            None,
            None,
            None,
            None,
        )
    digitos = _calcular_digitos_iban_ao(nba)
    iban = f"AO{digitos}{nba}"
    return ResultadoIban(
        iban=iban,
        valido=True,
        motivo=None,
        codigo_banco=nba[0:4],
        codigo_balcao=nba[4:8],
        numero_conta=nba[8:21],
        banco=obter_banco(nba[0:4]),
    )
