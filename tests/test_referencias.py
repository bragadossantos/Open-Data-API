from fastapi.testclient import TestClient

from app.main import app
from app.referencias import listar_todos_aeroportos

client = TestClient(app)


def test_country_info() -> None:
    resposta = client.get("/v1/country")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["iso_alpha2"] == "AO"
    assert dados["iso_alpha3"] == "AGO"
    assert dados["currency"]["code"] == "AOA"
    assert dados["timezone"]["iana"] == "Africa/Luanda"


def test_aeroportos_unicos_e_rotas() -> None:
    aeroportos = listar_todos_aeroportos()
    assert len({a.iata for a in aeroportos}) == len(aeroportos)
    assert len({a.icao for a in aeroportos}) == len(aeroportos)

    todos = client.get("/v1/airports")
    assert todos.status_code == 200
    assert len(todos.json()) == len(aeroportos)

    ibe = client.get("/v1/airports", params={"province": "ibe"})
    assert ibe.status_code == 200
    assert [a["iata"] for a in ibe.json()] == ["NBJ"]

    por_icao = client.get("/v1/airports/fnlu")
    assert por_icao.status_code == 200
    assert por_icao.json()["iata"] == "LAD"

    assert client.get("/v1/airports/ZZZ").status_code == 404
