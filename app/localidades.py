"""Bairros e localidades de Luanda — piloto OpenStreetMap (ODbL 1.0)."""

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "localidades_luanda.csv"


@dataclass(frozen=True)
class Localidade:
    osm_id: str
    name: str
    place_type: str
    province_code: str
    latitude: float
    longitude: float


@lru_cache
def listar_todas_localidades() -> tuple[Localidade, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            Localidade(
                osm_id=linha["osm_id"],
                name=linha["name"],
                place_type=linha["place_type"],
                province_code=linha["province_code"],
                latitude=float(linha["latitude"]),
                longitude=float(linha["longitude"]),
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_localidades(
    province: str | None = None,
    place_type: str | None = None,
    termo: str | None = None,
) -> list[Localidade]:
    itens = list(listar_todas_localidades())
    if province:
        p = province.strip().upper()
        itens = [loc for loc in itens if loc.province_code == p]
    if place_type:
        pt = place_type.strip().lower()
        itens = [loc for loc in itens if loc.place_type == pt]
    if termo:
        q = normalizar(termo)
        itens = [loc for loc in itens if q in normalizar(loc.name)]
    return itens
