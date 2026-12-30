"""Prefixos telefónicos e validação E.164 de Angola (INACOM)."""

import csv
import re
from dataclasses import dataclass
from enum import StrEnum
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "prefixos_telefone.csv"


class TipoPrefixo(StrEnum):
    FIXO = "fixo"
    MOVEL = "movel"


@dataclass(frozen=True)
class PrefixoTelefone:
    prefixo: str
    tipo: TipoPrefixo
    descricao: str
    operadora_ou_provincia: str


@dataclass(frozen=True)
class ResultadoTelefone:
    numero_normalizado: str
    valido: bool
    motivo: str | None
    tipo: str | None
    prefixo: str | None
    operadora_ou_provincia: str | None


@lru_cache
def listar_todos_prefixos() -> tuple[PrefixoTelefone, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            PrefixoTelefone(
                prefixo=linha["prefixo"],
                tipo=TipoPrefixo(linha["tipo"]),
                descricao=linha["descricao"],
                operadora_ou_provincia=linha["operadora_ou_provincia"],
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_prefixos(
    tipo: TipoPrefixo | None = None,
    termo: str | None = None,
) -> list[PrefixoTelefone]:
    itens = list(listar_todos_prefixos())
    if tipo is not None:
        itens = [p for p in itens if p.tipo is tipo]
    if termo:
        t = normalizar(termo)
        itens = [p for p in itens if t in normalizar(p.operadora_ou_provincia) or t in p.prefixo]
    return itens


def validar_telefone(numero_bruto: str) -> ResultadoTelefone:
    """Valida e classifica um número telefónico angolano (+244 + 9 dígitos)."""
    limpo = re.sub(r"[\s().-]+", "", numero_bruto)
    if limpo.startswith("+244"):
        nacional = limpo[4:]
    elif limpo.startswith("00244"):
        nacional = limpo[5:]
    elif limpo.startswith("244") and len(limpo) == 12:
        nacional = limpo[3:]
    else:
        nacional = limpo

    if not nacional.isdigit():
        return ResultadoTelefone(
            limpo,
            False,
            "Número deve conter apenas dígitos (e opcionalmente '+').",
            None,
            None,
            None,
        )

    # Números curtos (emergência / apoio ao consumidor) começam por 1.
    if nacional.startswith("1") and 3 <= len(nacional) <= 6:
        return ResultadoTelefone(nacional, True, None, "curto", "1", None)

    if len(nacional) != 9:
        return ResultadoTelefone(
            nacional,
            False,
            f"Número nacional angolano deve ter 9 dígitos (recebeu {len(nacional)}).",
            None,
            None,
            None,
        )

    normalizado = f"+244{nacional}"
    for item in listar_todos_prefixos():
        if nacional.startswith(item.prefixo):
            return ResultadoTelefone(
                normalizado,
                True,
                None,
                item.tipo.value,
                item.prefixo,
                item.operadora_ou_provincia,
            )

    if nacional.startswith("9"):
        return ResultadoTelefone(normalizado, True, None, "movel", nacional[:2], None)
    if nacional.startswith("3"):
        return ResultadoTelefone(normalizado, True, None, "fixo_nao_geografico", "3", None)
    if nacional.startswith("8"):
        return ResultadoTelefone(normalizado, True, None, "especial", "8", None)
    if nacional.startswith("2"):
        return ResultadoTelefone(normalizado, True, None, "fixo", nacional[:3], None)

    return ResultadoTelefone(
        normalizado,
        False,
        "Prefixo não reconhecido no Plano Nacional de Numeração de Angola.",
        None,
        None,
        None,
    )
