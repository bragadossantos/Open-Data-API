"""Índice curado de legislação e relações entre diplomas de Angola."""

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data" / "legislacao.csv"


@dataclass(frozen=True)
class Diploma:
    id: str
    kind: str
    number: str
    date: str | None
    official_gazette: str | None
    topic: str
    status: str
    subject: str
    amends: tuple[str, ...]
    repeals: tuple[str, ...]
    references: tuple[str, ...]


def _split_ids(valor: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in valor.split(";") if item.strip())


@lru_cache
def listar_toda_legislacao() -> tuple[Diploma, ...]:
    with _DADOS.open(encoding="utf-8", newline="") as ficheiro:
        return tuple(
            Diploma(
                id=linha["id"],
                kind=linha["kind"],
                number=linha["number"],
                date=linha["date"] or None,
                official_gazette=linha["official_gazette"] or None,
                topic=linha["topic"],
                status=linha["status"],
                subject=linha["subject"],
                amends=_split_ids(linha["amends"]),
                repeals=_split_ids(linha["repeals"]),
                references=_split_ids(linha["references"]),
            )
            for linha in csv.DictReader(ficheiro)
        )


def pesquisar_legislacao(
    topic: str | None = None,
    status: str | None = None,
    termo: str | None = None,
) -> list[Diploma]:
    itens = list(listar_toda_legislacao())
    if topic:
        t = topic.strip().lower()
        itens = [d for d in itens if d.topic.lower() == t]
    if status:
        s = status.strip().lower()
        itens = [d for d in itens if d.status.lower() == s]
    if termo:
        q = normalizar(termo)
        itens = [
            d
            for d in itens
            if q in normalizar(d.subject) or q in normalizar(d.number) or q in normalizar(d.id)
        ]
    return itens


def obter_diploma(diploma_id: str) -> Diploma | None:
    chave = diploma_id.strip().lower()
    for d in listar_toda_legislacao():
        if d.id.lower() == chave:
            return d
    return None
