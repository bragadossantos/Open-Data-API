from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import get_session
from app.main import app


@pytest.mark.parametrize(
    ("url", "codigo", "database"),
    [
        ("sqlite://", 200, "ok"),
        ("sqlite:////caminho/que/nao/existe.db", 503, "unavailable"),
    ],
)
def test_health(url: str, codigo: int, database: str) -> None:
    def sessao() -> Iterator[Session]:
        with Session(create_engine(url)) as session:
            yield session

    app.dependency_overrides[get_session] = sessao
    try:
        resposta = TestClient(app).get("/health")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == codigo
    assert resposta.json()["database"] == database


def test_root_devolve_info_e_links() -> None:
    resposta = TestClient(app).get("/")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["name"] == "Angola Open Data API"
    assert dados["docs"] == "/docs"
    assert "/v1/provinces" in dados["endpoints"]


def test_ping_sem_base_de_dados() -> None:
    resposta = TestClient(app).get("/ping")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_cors_permite_get_publico() -> None:
    resposta = TestClient(app).get(
        "/v1/holidays/2027",
        headers={"Origin": "https://exemplo.ao"},
    )
    assert resposta.status_code == 200
    assert resposta.headers.get("access-control-allow-origin") == "*"
    assert resposta.headers.get("cache-control") == "public, max-age=3600"


def test_ping_sem_cache_publico() -> None:
    resposta = TestClient(app).get("/ping")
    assert resposta.status_code == 200
    assert "cache-control" not in resposta.headers
