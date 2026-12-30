"""Carrega os CSV de `data/` na base de dados: `python -m app.seed`."""

import csv
from pathlib import Path
from typing import Any

from sqlalchemy import delete, insert
from sqlalchemy.orm import Session

from app.db import get_engine
from app.models import Comuna, Municipio, Provincia
from app.texto import normalizar

_DADOS = Path(__file__).parent.parent / "data"


def _ler(nome: str) -> list[dict[str, Any]]:
    with (_DADOS / f"{nome}.csv").open(encoding="utf-8", newline="") as ficheiro:
        return [
            {**linha, "nome_normalizado": normalizar(linha["nome"]), "pagina": int(linha["pagina"])}
            for linha in csv.DictReader(ficheiro)
        ]


def carregar(session: Session) -> dict[str, int]:
    """Substitui os dados de referência numa só transação. Pode correr várias vezes."""
    provincias = _ler("provincias")
    for provincia in provincias:
        del provincia["sede"]  # O nome da sede é o do município `sede_codigo`.
    municipios = _ler("municipios")
    for municipio in municipios:
        municipio["provincia_codigo"] = municipio.pop("provincia")
    comunas = _ler("comunas")
    for comuna in comunas:
        comuna["municipio_codigo"] = comuna.pop("municipio")

    with session.begin():
        for modelo in (Comuna, Municipio, Provincia):
            session.execute(delete(modelo))
        session.execute(insert(Provincia), provincias)
        session.execute(insert(Municipio), municipios)
        session.execute(insert(Comuna), comunas)

    return {"provincias": len(provincias), "municipios": len(municipios), "comunas": len(comunas)}


def main() -> None:
    with Session(get_engine()) as session:
        for nome, total in carregar(session).items():
            print(f"{nome}: {total}")


if __name__ == "__main__":
    main()
