from fastapi.testclient import TestClient

from app.localidades import listar_todas_localidades
from app.main import app

client = TestClient(app)


def test_localidades_piloto_osm() -> None:
    todas = listar_todas_localidades()
    assert len(todas) >= 100
    assert len({loc.osm_id for loc in todas}) == len(todas)

    pagina = client.get("/v1/localities", params={"limit": 10, "offset": 0})
    assert pagina.status_code == 200
    corpo = pagina.json()
    assert corpo["total"] == len(todas)
    assert len(corpo["items"]) == 10
    fonte = corpo["items"][0]["source"]
    assert fonte["type"] == "openstreetmap"
    assert fonte["license"] == "ODbL-1.0"

    pesquisa = client.get("/v1/localities", params={"q": "alvalade"})
    assert pesquisa.status_code == 200
    assert any(loc["name"] == "Alvalade" for loc in pesquisa.json()["items"])

    outra_prov = client.get("/v1/localities", params={"province": "BLA"})
    assert outra_prov.status_code == 200
    assert outra_prov.json()["total"] == 0
