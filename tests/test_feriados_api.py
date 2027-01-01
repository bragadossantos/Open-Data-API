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


def test_is_working_day_e_contagem() -> None:
    ponte = client.get("/v1/holidays/is-working-day", params={"date": "2027-02-05"})
    assert ponte.status_code == 200
    assert ponte.json()["is_working_day"] is False
    assert ponte.json()["reason"] == "bridge"

    feriado = client.get("/v1/holidays/is-working-day", params={"date": "2027-02-04"})
    assert feriado.status_code == 200
    assert feriado.json()["is_working_day"] is False
    assert feriado.json()["reason"] == "holiday"

    util = client.get("/v1/holidays/is-working-day", params={"date": "2027-02-03"})
    assert util.status_code == 200
    assert util.json()["is_working_day"] is True

    contagem = client.get(
        "/v1/holidays/working-days",
        params={"start": "2027-02-01", "end": "2027-02-07"},
    )
    assert contagem.status_code == 200
    corpo = contagem.json()
    assert corpo["total_days"] == 7
    assert corpo["working_days"] == 3
    assert corpo["holidays"] == 1
    assert corpo["bridges"] == 1
    assert corpo["weekends"] == 2

    invalido = client.get(
        "/v1/holidays/working-days",
        params={"start": "2027-02-10", "end": "2027-02-01"},
    )
    assert invalido.status_code == 400
