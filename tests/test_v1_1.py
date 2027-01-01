from fastapi.testclient import TestClient

from app.hospitais import listar_todos_hospitais
from app.main import app
from app.universidades import listar_todas_universidades
from app.veiculos import listar_codigos_matricula

client = TestClient(app)


def test_matriculas_e_validacao() -> None:
    codigos = listar_codigos_matricula()
    assert len(codigos) == 17

    lista = client.get("/v1/vehicles/plate-codes", params={"q": "luanda"})
    assert lista.status_code == 200
    assert lista.json()[0]["current_code"] == "LDA"

    atual = client.get("/v1/vehicles/validate-plate", params={"plate": "LDA-12-34-AB"})
    assert atual.status_code == 200
    assert atual.json()["valid"] is True
    assert atual.json()["format"] == "current"
    assert atual.json()["province"] == "Luanda"

    legado = client.get("/v1/vehicles/validate-plate", params={"plate": "LD 12-34-AB"})
    assert legado.status_code == 200
    assert legado.json()["valid"] is True
    assert legado.json()["format"] == "legacy"

    invalida = client.get("/v1/vehicles/validate-plate", params={"plate": "INVALIDA"})
    assert invalida.status_code == 200
    assert invalida.json()["valid"] is False


def test_universidades() -> None:
    todas = listar_todas_universidades()
    assert len({u.acronym for u in todas}) == len(todas)

    publicas = client.get("/v1/universities", params={"ownership": "public"})
    assert publicas.status_code == 200
    assert all(u["ownership"] == "public" for u in publicas.json())

    uan = client.get("/v1/universities/uan")
    assert uan.status_code == 200
    assert uan.json()["province_code"] == "LDA"

    assert client.get("/v1/universities/NOPE").status_code == 404


def test_hospitais() -> None:
    todos = listar_todos_hospitais()
    assert len({h.id for h in todos}) == len(todos)

    pediatria = client.get("/v1/hospitals", params={"q": "pediatria"})
    assert pediatria.status_code == 200
    assert any(h["id"] == "david-bernardino" for h in pediatria.json())

    hm = client.get("/v1/hospitals/josina-machel")
    assert hm.status_code == 200
    assert hm.json()["level"] == "tertiary"

    assert client.get("/v1/hospitals/nao-existe").status_code == 404
