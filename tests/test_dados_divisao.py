import csv
import re
from collections import defaultdict
from pathlib import Path

DADOS = Path(__file__).parent.parent / "data"


def ler(nome: str) -> list[dict[str, str]]:
    with (DADOS / f"{nome}.csv").open(encoding="utf-8", newline="") as ficheiro:
        return list(csv.DictReader(ficheiro))


PROVINCIAS = ler("provincias")
MUNICIPIOS = ler("municipios")
COMUNAS = ler("comunas")


def test_totais_da_lei_14_24() -> None:
    assert (len(PROVINCIAS), len(MUNICIPIOS), len(COMUNAS)) == (21, 326, 378)


def test_codigos_unicos() -> None:
    for linhas in (PROVINCIAS, MUNICIPIOS, COMUNAS):
        codigos = [linha["codigo"] for linha in linhas]
        assert len(codigos) == len(set(codigos))


def test_nomes_preenchidos_e_sem_espacos_a_mais() -> None:
    for linha in PROVINCIAS + MUNICIPIOS + COMUNAS:
        assert linha["nome"]
        assert linha["nome"] == " ".join(linha["nome"].split())


def test_numeracao_das_provincias_e_sequencial() -> None:
    assert [p["numero"] for p in PROVINCIAS] == [f"{n:02}" for n in range(1, 22)]


def test_municipios_numerados_sem_falhas_dentro_de_cada_provincia() -> None:
    numeros = {p["codigo"]: p["numero"] for p in PROVINCIAS}
    por_provincia: defaultdict[str, list[str]] = defaultdict(list)
    for municipio in MUNICIPIOS:
        por_provincia[municipio["provincia"]].append(municipio["codigo"])

    assert set(por_provincia) == set(numeros)
    for sigla, codigos in por_provincia.items():
        assert codigos == [f"{numeros[sigla]}{n:02}" for n in range(1, len(codigos) + 1)]


def test_codigo_da_comuna_segue_a_lei_8_25() -> None:
    siglas = {m["codigo"]: m["provincia"] for m in MUNICIPIOS}
    por_municipio: defaultdict[str, list[str]] = defaultdict(list)
    for comuna in COMUNAS:
        por_municipio[comuna["municipio"]].append(comuna["codigo"])

    assert set(por_municipio) <= set(siglas)
    for municipio, codigos in por_municipio.items():
        prefixo = f"AO{siglas[municipio]}{municipio}"
        assert codigos == [f"{prefixo}{n:02}" for n in range(1, len(codigos) + 1)]
        assert all(re.fullmatch(r"AO[A-Z]{3}\d{6}", codigo) for codigo in codigos)


def test_sede_e_um_municipio_da_propria_provincia() -> None:
    municipios = {m["codigo"]: m for m in MUNICIPIOS}
    for provincia in PROVINCIAS:
        sede = municipios[provincia["sede_codigo"]]
        assert sede["provincia"] == provincia["codigo"]
        assert sede["nome"] == provincia["sede"]
