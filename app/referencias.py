"""Dados de referência rápida de Angola: ISO, moeda, fuso horário e aeroportos."""

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_AEROPORTOS = Path(__file__).parent.parent / "data" / "aeroportos.csv"


@dataclass(frozen=True)
class Aeroporto:
    iata: str
    icao: str
    name: str
    city: str
    province_code: str
    latitude: float
    longitude: float


@lru_cache
def listar_todos_aeroportos() -> tuple[Aeroporto, ...]:
    with _AEROPORTOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            Aeroporto(
                iata=linha["iata"],
                icao=linha["icao"],
                name=linha["name"],
                city=linha["city"],
                province_code=linha["province_code"],
                latitude=float(linha["latitude"]),
                longitude=float(linha["longitude"]),
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_aeroportos(
    province: str | None = None,
    termo: str | None = None,
) -> list[Aeroporto]:
    itens = list(listar_todos_aeroportos())
    if province:
        p = province.strip().upper()
        itens = [a for a in itens if a.province_code == p]
    if termo:
        q = normalizar(termo)
        itens = [
            a
            for a in itens
            if q in normalizar(a.name)
            or q in normalizar(a.city)
            or q in a.iata.lower()
            or q in a.icao.lower()
        ]
    return itens


def obter_aeroporto(codigo: str) -> Aeroporto | None:
    chave = codigo.strip().upper()
    for a in listar_todos_aeroportos():
        if a.iata == chave or a.icao == chave:
            return a
    return None
