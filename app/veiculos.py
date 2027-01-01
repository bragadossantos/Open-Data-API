"""Siglas de matrículas automóveis e validação estrutural (Decreto Presidencial n.º 202/16)."""

import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "matriculas.csv"
_REGEX_MATRICULA = re.compile(r"^([A-Z]{2,3})-(\d{2})-(\d{2})-([A-Z]{2})$")


@dataclass(frozen=True)
class CodigoMatricula:
    legacy_code: str
    current_code: str
    province: str
    province_code: str


@dataclass(frozen=True)
class ResultadoMatricula:
    plate: str
    valid: bool
    verification_scope: str
    format: str | None
    prefix: str | None
    province: str | None
    province_code: str | None
    code_confirmed: bool | None
    reason: str | None


@lru_cache
def listar_codigos_matricula() -> tuple[CodigoMatricula, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            CodigoMatricula(
                legacy_code=linha["legacy_code"],
                current_code=linha["current_code"],
                province=linha["province"],
                province_code=linha["province_code"],
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_codigos_matricula(termo: str | None = None) -> list[CodigoMatricula]:
    itens = list(listar_codigos_matricula())
    if not termo:
        return itens
    q = normalizar(termo)
    return [
        c
        for c in itens
        if q in normalizar(c.province)
        or q == c.legacy_code.lower()
        or q == c.current_code.lower()
        or q == c.province_code.lower()
    ]


def validar_matricula(chapa_bruta: str) -> ResultadoMatricula:
    limpa = re.sub(r"\s+", "-", chapa_bruta.strip().upper())
    correspondencia = _REGEX_MATRICULA.match(limpa)
    if correspondencia is None:
        return ResultadoMatricula(
            plate=limpa,
            valid=False,
            verification_scope="format_only",
            format=None,
            prefix=None,
            province=None,
            province_code=None,
            code_confirmed=None,
            reason=(
                "Matrícula angolana deve seguir o padrão 'LDA-00-00-AA' ou legado 'LD-00-00-AA'."
            ),
        )
    prefixo = correspondencia.group(1)
    formato = "current" if len(prefixo) == 3 else "legacy"
    for item in listar_codigos_matricula():
        if prefixo in (item.current_code, item.legacy_code):
            return ResultadoMatricula(
                plate=limpa,
                valid=True,
                verification_scope="format_only",
                format=formato,
                prefix=prefixo,
                province=item.province,
                province_code=item.province_code,
                code_confirmed=True,
                reason=None,
            )
    return ResultadoMatricula(
        plate=limpa,
        valid=True,
        verification_scope="format_only",
        format=formato,
        prefix=prefixo,
        province=None,
        province_code=None,
        code_confirmed=False,
        reason=None,
    )
