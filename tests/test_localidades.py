from fastapi.testclient import TestClient

from app.localidades import listar_todas_localidades
from app.main import app

client = TestClient(app)


def test_localidades_multiprovincia_osm() -> None:
    todas = listar_todas_localidades()
    assert len(todas) >= 400
    assert len({loc.province_code for loc in todas}) >= 12
    assert len({loc.osm_id for loc in todas}) == len(todas)

    pagina = client.get("/v1/localities", params={"limit": 10, "offset": 0})
    assert pagina.status_code == 200
    corpo = pagina.json()
    assert corpo["total"] == len(todas)
    assert len(corpo["items"]) == 10
    fonte = corpo["items"][0]["source"]
    assert fonte["type"] == "openstreetmap"
    assert fonte["license"] == "ODbL-1.0"

    luanda = client.get("/v1/localities", params={"province": "lda", "q": "alvalade"})
    assert luanda.status_code == 200
    assert any(loc["name"] == "Alvalade" for loc in luanda.json()["items"])

    huambo = client.get("/v1/localities", params={"province": "hbo", "limit": 5})
    assert huambo.status_code == 200
    assert huambo.json()["total"] > 0

    lubango = client.get("/v1/localities", params={"province": "hla", "limit": 5})
    assert lubango.status_code == 200
    assert lubango.json()["total"] > 0
