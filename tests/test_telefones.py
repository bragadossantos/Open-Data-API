from fastapi.testclient import TestClient

from app.main import app
from app.telefones import listar_todos_prefixos, validar_telefone

client = TestClient(app)


def test_prefixos_unicos() -> None:
    prefixos = listar_todos_prefixos()
    chaves = [p.prefixo for p in prefixos]
    assert len(chaves) == len(set(chaves))


def test_listar_e_filtrar_prefixos() -> None:
    todos = client.get("/v1/phones/prefixes")
    assert todos.status_code == 200
    assert len(todos.json()) == len(listar_todos_prefixos())

    fixos = client.get("/v1/phones/prefixes", params={"type": "fixed"})
    assert fixos.status_code == 200
    assert all(p["type"] == "fixed" for p in fixos.json())

    luanda = client.get("/v1/phones/prefixes", params={"q": "luanda"})
    assert luanda.status_code == 200
    assert all(p["operator_or_province"] == "Luanda" for p in luanda.json())


def test_validar_telefones() -> None:
    movel = client.get("/v1/phones/validate", params={"number": "+244 923 456 789"})
    assert movel.status_code == 200
    assert movel.json()["valid"] is True
    assert movel.json()["normalized_number"] == "+244923456789"
    assert movel.json()["type"] == "mobile"

    fixo = validar_telefone("00244222123456")
    assert fixo.valido is True
    assert fixo.tipo == "fixo"
    assert fixo.operadora_ou_provincia == "Luanda"

    curto = validar_telefone("15555")
    assert curto.valido is True
    assert curto.tipo == "curto"

    curto_invalido = validar_telefone("92345")
    assert curto_invalido.valido is False

    nao_numerico = validar_telefone("923ABC789")
    assert nao_numerico.valido is False
