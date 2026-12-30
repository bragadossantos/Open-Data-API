from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.models import Comuna, Municipio, Provincia
from app.seed import carregar
from app.texto import normalizar


def test_normalizar() -> None:
    assert normalizar("  Uíge ") == "uige"
    assert normalizar("Moçâmedes") == "mocamedes"


def test_migracoes_correspondem_aos_modelos(alembic_config: Config, engine: Engine) -> None:
    command.check(alembic_config)


def test_seed_pode_correr_duas_vezes(engine: Engine) -> None:
    for _ in range(2):
        with Session(engine) as session:
            totais = carregar(session)
    assert totais == {"provincias": 21, "municipios": 326, "comunas": 378}

    with Session(engine) as session:
        for modelo, total in ((Provincia, 21), (Municipio, 326), (Comuna, 378)):
            assert session.scalar(select(func.count()).select_from(modelo)) == total
        uige = session.get_one(Provincia, "UGE")
        assert uige.nome_normalizado == "uige"
        assert session.get_one(Municipio, uige.sede_codigo).nome == "Uíge"
