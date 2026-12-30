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
    resposta = client.get("/v1/provincias")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) == 21
    assert dados[0]["numero"] == "01"
    assert dados[0]["fonte"]["diploma"] == "Lei n.º 8/25, de 16 de Setembro"


def test_pesquisar_provincia_sem_acentos(client: TestClient) -> None:
    resposta = client.get("/v1/provincias", params={"q": "uige"})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert [p["codigo"] for p in dados] == ["UGE"]
    assert dados[0]["nome"] == "Uíge"
    assert dados[0]["sede"] == "Uíge"


def test_obter_provincia_e_404(client: TestClient) -> None:
    ok = client.get("/v1/provincias/uge")
    assert ok.status_code == 200
    assert ok.json()["codigo"] == "UGE"

    nao_existe = client.get("/v1/provincias/XXX")
    assert nao_existe.status_code == 404


def test_municipios_da_provincia(client: TestClient) -> None:
    resposta = client.get("/v1/provincias/uge/municipios")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) > 0
    assert all(m["provincia_codigo"] == "UGE" for m in dados)

    assert client.get("/v1/provincias/XXX/municipios").status_code == 404


def test_listar_municipios_com_paginacao_e_filtros(client: TestClient) -> None:
    todos = client.get("/v1/municipios", params={"limite": 10, "deslocamento": 0})
    assert todos.status_code == 200
    corpo = todos.json()
    assert corpo["total"] == 326
    assert corpo["limite"] == 10
    assert corpo["deslocamento"] == 0
    assert len(corpo["itens"]) == 10

    pesquisa = client.get("/v1/municipios", params={"q": "mocamedes"})
    assert pesquisa.status_code == 200
    assert any(m["nome"] == "Moçâmedes" for m in pesquisa.json()["itens"])

    por_provincia = client.get("/v1/municipios", params={"provincia": "uge", "limite": 100})
    assert por_provincia.status_code == 200
    assert por_provincia.json()["total"] > 0
    assert all(m["provincia_codigo"] == "UGE" for m in por_provincia.json()["itens"])


def test_obter_municipio_e_404(client: TestClient) -> None:
    ok = client.get("/v1/municipios/0102")
    assert ok.status_code == 200
    assert ok.json()["codigo"] == "0102"
    assert client.get("/v1/municipios/9999").status_code == 404


def test_comunas_do_municipio(client: TestClient) -> None:
    resposta = client.get("/v1/municipios/0102/comunas")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert len(dados) > 0
    assert all(c["municipio_codigo"] == "0102" for c in dados)

    assert client.get("/v1/municipios/9999/comunas").status_code == 404


def test_listar_e_obter_comunas(client: TestClient) -> None:
    todos = client.get("/v1/comunas", params={"limite": 5})
    assert todos.status_code == 200
    assert todos.json()["total"] == 378
    assert len(todos.json()["itens"]) == 5

    por_provincia = client.get("/v1/comunas", params={"provincia": "cda", "limite": 100})
    assert por_provincia.status_code == 200
    assert por_provincia.json()["total"] > 0
    assert all(c["codigo"].startswith("AOCDA") for c in por_provincia.json()["itens"])

    primeira = por_provincia.json()["itens"][0]["codigo"]
    detalhe = client.get(f"/v1/comunas/{primeira.lower()}")
    assert detalhe.status_code == 200
    assert detalhe.json()["codigo"] == primeira

    assert client.get("/v1/comunas/AOCDA999999").status_code == 404
