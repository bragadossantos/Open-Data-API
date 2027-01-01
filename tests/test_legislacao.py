from fastapi.testclient import TestClient

from app.legislacao import listar_toda_legislacao
from app.main import app

client = TestClient(app)


def test_integridade_das_relacoes_entre_diplomas() -> None:
    diplomas = listar_toda_legislacao()
    ids = {d.id for d in diplomas}
    assert len(ids) == len(diplomas)
    for d in diplomas:
        assert d.status in ("active", "repealed")
        for ref in d.amends + d.repeals + d.references:
            assert ref in ids, f"Referência '{ref}' em '{d.id}' não existe em legislacao.csv"


def test_listar_e_filtrar_legislacao() -> None:
    todos = client.get("/v1/legislation")
    assert todos.status_code == 200
    assert len(todos.json()) == len(listar_toda_legislacao())

    feriados = client.get("/v1/legislation", params={"topic": "holidays"})
    assert feriados.status_code == 200
    assert {d["id"] for d in feriados.json()} == {"lei-11-18", "lei-10-11"}

    revogados = client.get("/v1/legislation", params={"status": "repealed"})
    assert revogados.status_code == 200
    assert any(d["id"] == "de-366-17" for d in revogados.json())

    pesquisa = client.get("/v1/legislation", params={"q": "proteccao"})
    assert pesquisa.status_code == 200
    assert any(d["id"] == "lei-22-11" for d in pesquisa.json())


def test_obter_diploma_e_404() -> None:
    lei = client.get("/v1/legislation/lei-11-18")
    assert lei.status_code == 200
    assert lei.json()["relations"]["amends"] == ["lei-10-11"]

    dp = client.get("/v1/legislation/dp-245-21")
    assert dp.status_code == 200
    assert dp.json()["relations"]["repeals"] == ["de-366-17"]

    assert client.get("/v1/legislation/nao-existe").status_code == 404
