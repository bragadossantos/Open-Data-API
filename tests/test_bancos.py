from fastapi.testclient import TestClient

from app.bancos import _mod97_valido, listar_todos_bancos, validar_iban
from app.main import app

client = TestClient(app)


def test_bancos_codigos_unicos_e_prefixo_iban() -> None:
    bancos = listar_todos_bancos()
    assert len(bancos) >= 20
    codigos = [b.codigo for b in bancos]
    assert len(codigos) == len(set(codigos))
    for banco in bancos:
        assert len(banco.codigo) == 4
        assert banco.codigo.isdigit()
        assert banco.prefixo_iban == f"AO06{banco.codigo}"


def test_listar_e_pesquisar_bancos() -> None:
    todos = client.get("/v1/bancos")
    assert todos.status_code == 200
    assert len(todos.json()) == len(listar_todos_bancos())

    bai = client.get("/v1/bancos", params={"q": "investimentos"})
    assert bai.status_code == 200
    assert any(b["sigla"] == "BAI" for b in bai.json())


def test_obter_banco_por_codigo_ou_sigla() -> None:
    por_sigla = client.get("/v1/bancos/bai")
    assert por_sigla.status_code == 200
    assert por_sigla.json()["codigo"] == "0040"
    assert por_sigla.json()["swift"] == "BAIPAOLU"

    por_codigo = client.get("/v1/bancos/0051")
    assert por_codigo.status_code == 200
    assert por_codigo.json()["sigla"] == "BIC"

    assert client.get("/v1/bancos/XXXX").status_code == 404


def test_validar_iban_valido_e_invalidos() -> None:
    # Exemplo oficial documentado em Angola (Banco Sol, 0044)
    iban_valido = "AO06 0044 0000 6729 5030 1010 2"
    assert _mod97_valido(iban_valido.replace(" ", ""))
    resposta = client.get("/v1/bancos/validar-iban", params={"iban": iban_valido})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["valido"] is True
    assert dados["codigo_banco"] == "0044"
    assert dados["banco"]["sigla"] == "BSOL"

    invalido_checksum = validar_iban("AO06004400006729503010103")
    assert invalido_checksum.valido is False
    assert invalido_checksum.banco is not None

    invalido_pais = validar_iban("PT50000201231234567890154")
    assert invalido_pais.valido is False

    invalido_tamanho = validar_iban("AO060040")
    assert invalido_tamanho.valido is False
