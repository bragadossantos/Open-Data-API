from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import get_session
from app.main import app


@pytest.mark.parametrize(
    ("url", "codigo", "base_de_dados"),
    [
        ("sqlite://", 200, "ok"),
        ("sqlite:////caminho/que/nao/existe.db", 503, "indisponivel"),
    ],
)
def test_health(url: str, codigo: int, base_de_dados: str) -> None:
    def sessao() -> Iterator[Session]:
        with Session(create_engine(url)) as session:
            yield session

    app.dependency_overrides[get_session] = sessao
    try:
        resposta = TestClient(app).get("/health")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == codigo
    assert resposta.json()["base_de_dados"] == base_de_dados


def test_ping_sem_base_de_dados() -> None:
    resposta = TestClient(app).get("/ping")
    assert resposta.status_code == 200
    assert resposta.json() == {"estado": "ok"}


def test_cors_permite_get_publico() -> None:
    resposta = TestClient(app).get(
        "/v1/feriados/2027",
        headers={"Origin": "https://exemplo.ao"},
    )
    assert resposta.status_code == 200
    assert resposta.headers.get("access-control-allow-origin") == "*"
