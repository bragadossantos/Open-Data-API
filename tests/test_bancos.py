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
    todos = client.get("/v1/banks")
    assert todos.status_code == 200
    assert len(todos.json()) == len(listar_todos_bancos())

    bai = client.get("/v1/banks", params={"q": "investimentos"})
    assert bai.status_code == 200
    assert any(b["acronym"] == "BAI" for b in bai.json())


def test_obter_banco_por_codigo_ou_sigla() -> None:
    por_sigla = client.get("/v1/banks/bai")
    assert por_sigla.status_code == 200
    assert por_sigla.json()["code"] == "0040"
    assert por_sigla.json()["swift"] == "BAIPAOLU"

    por_codigo = client.get("/v1/banks/0051")
    assert por_codigo.status_code == 200
    assert por_codigo.json()["acronym"] == "BIC"

    assert client.get("/v1/banks/XXXX").status_code == 404


def test_validar_iban_valido_e_invalidos() -> None:
    # Exemplo oficial documentado em Angola (Banco Sol, 0044)
    iban_valido = "AO06 0044 0000 6729 5030 1010 2"
    assert _mod97_valido(iban_valido.replace(" ", ""))
    resposta = client.get("/v1/banks/validate-iban", params={"iban": iban_valido})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["valid"] is True
    assert dados["bank_code"] == "0044"
    assert dados["bank"]["acronym"] == "BSOL"

    invalido_checksum = validar_iban("AO06004400006729503010103")
    assert invalido_checksum.valido is False
    assert invalido_checksum.banco is not None

    invalido_pais = validar_iban("PT50000201231234567890154")
    assert invalido_pais.valido is False

    invalido_tamanho = validar_iban("AO060040")
    assert invalido_tamanho.valido is False


def test_validar_nba_e_converter_para_iban() -> None:
    resposta = client.get("/v1/banks/validate-nba", params={"nba": "004400006729503010102"})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["valid"] is True
    assert dados["iban"] == "AO06004400006729503010102"
    assert dados["bank"]["acronym"] == "BSOL"

    invalido = client.get("/v1/banks/validate-nba", params={"nba": "00440000"})
    assert invalido.status_code == 200
    assert invalido.json()["valid"] is False
