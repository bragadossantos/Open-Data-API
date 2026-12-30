import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine

RAIZ = Path(__file__).parent.parent


@pytest.fixture
def alembic_config(tmp_path: Path) -> Config:
    """SQLite por defeito; no CI, TEST_DATABASE_URL aponta para o PostgreSQL."""
    url = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{tmp_path / 'teste.db'}")
    config = Config(RAIZ / "alembic.ini")
    config.set_main_option("script_location", str(RAIZ / "migrations"))
    config.set_main_option("sqlalchemy.url", url)
    return config


@pytest.fixture
def engine(alembic_config: Config) -> Iterator[Engine]:
    command.upgrade(alembic_config, "head")
    url = alembic_config.get_main_option("sqlalchemy.url")
    assert url
    engine = create_engine(url)
    yield engine
    engine.dispose()
    command.downgrade(alembic_config, "base")
