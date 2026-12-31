from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_listar_feriados_de_2027() -> None:
    resposta = client.get("/v1/holidays/2027")
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["year"] == 2027
    assert corpo["source"]["act"] == "Lei n.º 11/18, de 28 de Setembro"
    feriados = [d for d in corpo["days"] if d["type"] == "holiday"]
    celebracoes = [d for d in corpo["days"] if d["type"] == "observance"]
    pontes = [d for d in corpo["days"] if d["type"] == "bridge"]
    assert len(feriados) == 12
    assert len(celebracoes) == 8
    assert len(pontes) > 0


def test_filtrar_feriados_por_tipo() -> None:
    resposta = client.get("/v1/holidays", params={"year": 2027, "type": "bridge"})
    assert resposta.status_code == 200
    dias = resposta.json()["days"]
    assert len(dias) > 0
    assert all(d["type"] == "bridge" for d in dias)


def test_ano_anterior_a_2019_e_recusado() -> None:
    assert client.get("/v1/holidays/2018").status_code == 422
    assert client.get("/v1/holidays", params={"year": 2018}).status_code == 422


def test_ano_por_defeito_responde_200() -> None:
    resposta = client.get("/v1/holidays")
    assert resposta.status_code == 200
    assert resposta.json()["year"] >= 2019
