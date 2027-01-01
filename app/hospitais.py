"""Hospitais públicos de referência em Angola (MINSA)."""

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "hospitais.csv"


@dataclass(frozen=True)
class Hospital:
    id: str
    name: str
    level: str
    specialty: str
    province_code: str


@lru_cache
def listar_todos_hospitais() -> tuple[Hospital, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            Hospital(
                id=linha["id"],
                name=linha["name"],
                level=linha["level"],
                specialty=linha["specialty"],
                province_code=linha["province_code"],
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_hospitais(
    level: str | None = None,
    province: str | None = None,
    termo: str | None = None,
) -> list[Hospital]:
    itens = list(listar_todos_hospitais())
    if level:
        lv = level.strip().lower()
        itens = [h for h in itens if h.level == lv]
    if province:
        p = province.strip().upper()
        itens = [h for h in itens if h.province_code == p]
    if termo:
        q = normalizar(termo)
        itens = [
            h
            for h in itens
            if q in normalizar(h.name) or q in normalizar(h.specialty) or q in normalizar(h.id)
        ]
    return itens


def obter_hospital(hospital_id: str) -> Hospital | None:
    chave = hospital_id.strip().lower()
    for h in listar_todos_hospitais():
        if h.id.lower() == chave:
            return h
    return None
