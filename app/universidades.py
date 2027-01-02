"""Instituições de ensino superior reconhecidas em Angola (MESCTI — fase 1)."""

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "universidades.csv"


@dataclass(frozen=True)
class Universidade:
    acronym: str
    name: str
    ownership: str
    province_code: str


@lru_cache
def listar_todas_universidades() -> tuple[Universidade, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            Universidade(
                acronym=linha["acronym"],
                name=linha["name"],
                ownership=linha["ownership"],
                province_code=linha["province_code"],
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_universidades(
    ownership: str | None = None,
    province: str | None = None,
    termo: str | None = None,
) -> list[Universidade]:
    itens = list(listar_todas_universidades())
    if ownership:
        o = ownership.strip().lower()
        itens = [u for u in itens if u.ownership == o]
    if province:
        p = province.strip().upper()
        itens = [u for u in itens if u.province_code == p]
    if termo:
        q = normalizar(termo)
        itens = [u for u in itens if q in normalizar(u.name) or q in normalizar(u.acronym)]
    return itens


def obter_universidade(sigla: str) -> Universidade | None:
    chave = sigla.strip().upper()
    for u in listar_todas_universidades():
        if u.acronym.upper() == chave:
            return u
    return None
