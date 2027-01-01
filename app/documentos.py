"""Validação estrutural (format-only) de BI, NIF e Passaporte/MRZ de Angola.

Em conformidade com a Lei n.º 22/11 (Lei de Protecção de Dados Pessoais):
nenhum dado é consultado em bases externas nem armazenado.
"""

import re
from dataclasses import dataclass

# As 18 siglas de 2 letras do BI confirmadas para as províncias anteriores à Lei n.º 14/24.
# As novas províncias (Icolo e Bengo, Moxico Leste, Cuando e eventual alteração de Cubango)
# ainda não têm confirmação pública oficial, por isso não rejeitamos siglas desconhecidas.
SIGLAS_BI_CONFIRMADAS: dict[str, str] = {
    "BO": "Bengo",
    "BA": "Benguela",
    "BE": "Bié",
    "CA": "Cabinda",
    "CC": "Cuando Cubango",
    "KN": "Cuanza-Norte",
    "KS": "Cuanza-Sul",
    "CN": "Cunene",
    "HO": "Huambo",
    "HA": "Huíla",
    "LA": "Luanda",
    "LN": "Lunda-Norte",
    "LS": "Lunda-Sul",
    "ME": "Malanje",
    "MO": "Moxico",
    "NE": "Namibe",
    "UE": "Uíge",
    "ZA": "Zaire",
}

_REGEX_BI = re.compile(r"^(\d{9})([A-Z]{2})(\d{3})$")
_REGEX_NIF_EMPRESA = re.compile(r"^5\d{9}$")
_REGEX_PASSAPORTE = re.compile(r"^([A-Z]{1,2})(\d{7})$")
_PESOS_MRZ = (7, 3, 1)


@dataclass(frozen=True)
class ResultadoBi:
    number: str
    valid: bool
    reason: str | None
    serial_number: str | None
    province_code: str | None
    province_name: str | None
    province_code_confirmed: bool | None
    registry_office_code: str | None


@dataclass(frozen=True)
class ResultadoNif:
    nif: str
    valid: bool
    type: str | None
    reason: str | None
    province_code: str | None
    province_name: str | None
    province_code_confirmed: bool | None


@dataclass(frozen=True)
class ResultadoMrz:
    valid: bool
    issuing_country: str | None
    document_number_check_valid: bool | None
    birth_date_check_valid: bool | None
    expiry_date_check_valid: bool | None
    composite_check_valid: bool | None
    reason: str | None


@dataclass(frozen=True)
class ResultadoPassaporte:
    number: str
    valid: bool
    reason: str | None
    mrz: ResultadoMrz | None


def _limpar(valor: str) -> str:
    return re.sub(r"[\s.-]+", "", valor).upper()


def validar_bi(numero_bruto: str) -> ResultadoBi:
    numero = _limpar(numero_bruto)
    correspondencia = _REGEX_BI.match(numero)
    if correspondencia is None:
        return ResultadoBi(
            numero,
            False,
            "BI angolano deve ter 14 caracteres: 9 dígitos + 2 letras + 3 dígitos.",
            None,
            None,
            None,
            None,
            None,
        )
    serie, sigla, posto = correspondencia.groups()
    provincia = SIGLAS_BI_CONFIRMADAS.get(sigla)
    return ResultadoBi(
        number=numero,
        valid=True,
        reason=None,
        serial_number=serie,
        province_code=sigla,
        province_name=provincia,
        province_code_confirmed=provincia is not None,
        registry_office_code=posto,
    )


def validar_nif(nif_bruto: str) -> ResultadoNif:
    nif = _limpar(nif_bruto)
    if len(nif) == 10:
        if _REGEX_NIF_EMPRESA.match(nif):
            return ResultadoNif(nif, True, "company", None, None, None, None)
        return ResultadoNif(
            nif,
            False,
            "company",
            "NIF de pessoa colectiva deve ter 10 dígitos numéricos e começar por '5'.",
            None,
            None,
            None,
        )
    if len(nif) == 14:
        bi = validar_bi(nif)
        if bi.valid:
            return ResultadoNif(
                nif,
                True,
                "individual",
                None,
                bi.province_code,
                bi.province_name,
                bi.province_code_confirmed,
            )
        return ResultadoNif(
            nif,
            False,
            "individual",
            "NIF de pessoa singular deve seguir o padrão de 14 caracteres do BI.",
            None,
            None,
            None,
        )
    return ResultadoNif(
        nif,
        False,
        None,
        "NIF angolano deve ter 10 dígitos (empresa) ou 14 caracteres (singular).",
        None,
        None,
        None,
    )


def _valor_mrz(caractere: str) -> int:
    if caractere == "<":
        return 0
    if caractere.isdigit():
        return int(caractere)
    return ord(caractere) - 55


def _digito_controlo_mrz(campo: str) -> str:
    total = sum(_valor_mrz(c) * _PESOS_MRZ[i % 3] for i, c in enumerate(campo))
    return str(total % 10)


def validar_mrz_td3(linha1_bruta: str, linha2_bruta: str) -> ResultadoMrz:
    """Valida as 2 linhas MRZ (ICAO Doc 9303 TD3, 44 caracteres cada)."""
    linha1 = linha1_bruta.strip().upper()
    linha2 = linha2_bruta.strip().upper()
    if len(linha1) != 44 or len(linha2) != 44:
        return ResultadoMrz(
            False,
            None,
            None,
            None,
            None,
            None,
            "Cada linha MRZ de passaporte (TD3) deve ter exactamente 44 caracteres.",
        )
    if not re.fullmatch(r"[A-Z0-9<]{44}", linha1) or not re.fullmatch(r"[A-Z0-9<]{44}", linha2):
        return ResultadoMrz(
            False,
            None,
            None,
            None,
            None,
            None,
            "Linhas MRZ devem conter apenas letras maiúsculas A-Z, dígitos 0-9 e '<'.",
        )
    pais_emissor = linha1[2:5]
    doc_ok = _digito_controlo_mrz(linha2[0:9]) == linha2[9]
    nasc_ok = _digito_controlo_mrz(linha2[13:19]) == linha2[19]
    val_ok = _digito_controlo_mrz(linha2[21:27]) == linha2[27]
    composto_fonte = linha2[0:10] + linha2[13:20] + linha2[21:43]
    composto_ok = _digito_controlo_mrz(composto_fonte) == linha2[43]
    valido = doc_ok and nasc_ok and val_ok and composto_ok and pais_emissor == "AGO"
    motivo: str | None = None
    if pais_emissor != "AGO":
        motivo = f"País emissor na MRZ é '{pais_emissor}', esperado 'AGO'."
    elif not (doc_ok and nasc_ok and val_ok and composto_ok):
        motivo = "Um ou mais dígitos de controlo ICAO Doc 9303 falharam."
    return ResultadoMrz(
        valid=valido,
        issuing_country=pais_emissor,
        document_number_check_valid=doc_ok,
        birth_date_check_valid=nasc_ok,
        expiry_date_check_valid=val_ok,
        composite_check_valid=composto_ok,
        reason=motivo,
    )


def validar_passaporte(
    numero_bruto: str,
    mrz_line1: str | None = None,
    mrz_line2: str | None = None,
) -> ResultadoPassaporte:
    numero = _limpar(numero_bruto)
    formato_ok = _REGEX_PASSAPORTE.match(numero) is not None
    mrz_resultado: ResultadoMrz | None = None
    if mrz_line1 is not None or mrz_line2 is not None:
        if not mrz_line1 or not mrz_line2:
            mrz_resultado = ResultadoMrz(
                False,
                None,
                None,
                None,
                None,
                None,
                "Envie ambas as linhas MRZ (mrz_line1 e mrz_line2).",
            )
        else:
            mrz_resultado = validar_mrz_td3(mrz_line1, mrz_line2)

    if not formato_ok:
        return ResultadoPassaporte(
            numero,
            False,
            "Número do passaporte angolano deve seguir o padrão de 1–2 letras + 7 dígitos.",
            mrz_resultado,
        )
    if mrz_resultado is not None and not mrz_resultado.valid:
        return ResultadoPassaporte(numero, False, mrz_resultado.reason, mrz_resultado)
    return ResultadoPassaporte(numero, True, None, mrz_resultado)

