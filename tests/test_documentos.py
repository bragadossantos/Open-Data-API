from fastapi.testclient import TestClient

from app.documentos import _digito_controlo_mrz
from app.main import app

client = TestClient(app)


def test_validate_bi_confirmado_novo_e_invalido() -> None:
    ok = client.get("/v1/documents/validate-bi", params={"number": "005404692BO043"})
    assert ok.status_code == 200
    dados = ok.json()
    assert dados["valid"] is True
    assert dados["verification_scope"] == "format_only"
    assert dados["province_code"] == "BO"
    assert dados["province_name"] == "Bengo"
    assert dados["province_code_confirmed"] is True

    nova_provincia = client.get("/v1/documents/validate-bi", params={"number": "001234567IB001"})
    assert nova_provincia.status_code == 200
    assert nova_provincia.json()["valid"] is True
    assert nova_provincia.json()["province_code_confirmed"] is False

    invalido = client.get("/v1/documents/validate-bi", params={"number": "12345LA001"})
    assert invalido.status_code == 200
    assert invalido.json()["valid"] is False


def test_validate_nif_empresa_e_singular() -> None:
    empresa = client.get("/v1/documents/validate-nif", params={"nif": "5412345678"})
    assert empresa.status_code == 200
    assert empresa.json()["valid"] is True
    assert empresa.json()["type"] == "company"
    assert empresa.json()["verification_scope"] == "format_only"

    empresa_invalida = client.get("/v1/documents/validate-nif", params={"nif": "7412345678"})
    assert empresa_invalida.status_code == 200
    assert empresa_invalida.json()["valid"] is False

    singular = client.get("/v1/documents/validate-nif", params={"nif": "003714911HA034"})
    assert singular.status_code == 200
    assert singular.json()["valid"] is True
    assert singular.json()["type"] == "individual"
    assert singular.json()["province_name"] == "Huíla"


def _montar_mrz_ago(doc_num: str, nasc: str, val: str, sexo: str = "M") -> tuple[str, str]:
    linha1 = "P<AGO" + "SILVA<<JOAO".ljust(39, "<")
    campo_doc = doc_num.ljust(9, "<")
    dc_doc = _digito_controlo_mrz(campo_doc)
    dc_nasc = _digito_controlo_mrz(nasc)
    dc_val = _digito_controlo_mrz(val)
    opcional = "<" * 14
    dc_opc = _digito_controlo_mrz(opcional)
    parcial = f"{campo_doc}{dc_doc}AGO{nasc}{dc_nasc}{sexo}{val}{dc_val}{opcional}{dc_opc}"
    dc_comp = _digito_controlo_mrz(parcial[0:10] + parcial[13:20] + parcial[21:43])
    linha2 = parcial + dc_comp
    assert len(linha1) == 44 and len(linha2) == 44
    return linha1, linha2


def test_validate_passport_e_mrz() -> None:
    simples = client.get("/v1/documents/validate-passport", params={"number": "N1234567"})
    assert simples.status_code == 200
    assert simples.json()["valid"] is True
    assert simples.json()["verification_scope"] == "format_only"

    l1, l2 = _montar_mrz_ago("N1234567", "900101", "300101")
    com_mrz = client.get(
        "/v1/documents/validate-passport",
        params={"number": "N1234567", "mrz_line1": l1, "mrz_line2": l2},
    )
    assert com_mrz.status_code == 200
    assert com_mrz.json()["valid"] is True
    assert com_mrz.json()["mrz"]["issuing_country"] == "AGO"
    assert com_mrz.json()["mrz"]["composite_check_valid"] is True

    l2_errada = l2[:-1] + ("0" if l2[-1] != "0" else "1")
    com_erro = client.get(
        "/v1/documents/validate-passport",
        params={"number": "N1234567", "mrz_line1": l1, "mrz_line2": l2_errada},
    )
    assert com_erro.status_code == 200
    assert com_erro.json()["valid"] is False
    assert com_erro.json()["mrz"]["composite_check_valid"] is False

