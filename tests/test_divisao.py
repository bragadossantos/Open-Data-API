from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.db import get_session
from app.main import app
from app.seed import carregar


@pytest.fixture
def client(engine: Engine) -> Iterator[TestClient]:
    with Session(engine) as session:
        carregar(session)

    def sessao() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = sessao
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_listar_provincias(client: TestClient) -> None:
    resposta = client.get("/v1/provinces")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) == 21
    assert dados[0]["number"] == "01"
    assert dados[0]["source"]["act"] == "Lei n.º 8/25, de 16 de Setembro"


def test_pesquisar_provincia_sem_acentos(client: TestClient) -> None:
    resposta = client.get("/v1/provinces", params={"q": "uige"})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert [p["code"] for p in dados] == ["UGE"]
    assert dados[0]["name"] == "Uíge"
    assert dados[0]["headquarters"] == "Uíge"


def test_obter_provincia_e_404(client: TestClient) -> None:
    ok = client.get("/v1/provinces/uge")
    assert ok.status_code == 200
    assert ok.json()["code"] == "UGE"

    nao_existe = client.get("/v1/provinces/XXX")
    assert nao_existe.status_code == 404


def test_municipios_da_provincia(client: TestClient) -> None:
    resposta = client.get("/v1/provinces/uge/municipalities")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) > 0
    assert all(m["province_code"] == "UGE" for m in dados)

    assert client.get("/v1/provinces/XXX/municipalities").status_code == 404


def test_listar_municipios_com_paginacao_e_filtros(client: TestClient) -> None:
    todos = client.get("/v1/municipalities", params={"limit": 10, "offset": 0})
    assert todos.status_code == 200
    corpo = todos.json()
    assert corpo["total"] == 326
    assert corpo["limit"] == 10
    assert corpo["offset"] == 0
    assert len(corpo["items"]) == 10

    pesquisa = client.get("/v1/municipalities", params={"q": "mocamedes"})
    assert pesquisa.status_code == 200
    assert any(m["name"] == "Moçâmedes" for m in pesquisa.json()["items"])

    por_provincia = client.get("/v1/municipalities", params={"province": "uge", "limit": 100})
    assert por_provincia.status_code == 200
    assert por_provincia.json()["total"] > 0
    assert all(m["province_code"] == "UGE" for m in por_provincia.json()["items"])


def test_obter_municipio_e_404(client: TestClient) -> None:
    ok = client.get("/v1/municipalities/0102")
    assert ok.status_code == 200
    assert ok.json()["code"] == "0102"
    assert client.get("/v1/municipalities/9999").status_code == 404


def test_comunas_do_municipio(client: TestClient) -> None:
    resposta = client.get("/v1/municipalities/0102/communes")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) > 0
    assert all(c["municipality_code"] == "0102" for c in dados)

    assert client.get("/v1/municipalities/9999/communes").status_code == 404


def test_listar_e_obter_comunas(client: TestClient) -> None:
    todos = client.get("/v1/communes", params={"limit": 5})
    assert todos.status_code == 200
    assert todos.json()["total"] == 378
    assert len(todos.json()["items"]) == 5

    por_provincia = client.get("/v1/communes", params={"province": "cda", "limit": 100})
    assert por_provincia.status_code == 200
    assert por_provincia.json()["total"] > 0
    assert all(c["code"].startswith("AOCDA") for c in por_provincia.json()["items"])

    primeira = por_provincia.json()["items"][0]["code"]
    detalhe = client.get(f"/v1/communes/{primeira.lower()}")
    assert detalhe.status_code == 200
    assert detalhe.json()["code"] == primeira

    assert client.get("/v1/communes/AOCDA999999").status_code == 404
