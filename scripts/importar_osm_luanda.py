"""Importa bairros e localidades de Luanda a partir do OpenStreetMap (Overpass API).

Licença dos dados obtidos: ODbL 1.0 (© OpenStreetMap contributors).
Uso:
    python scripts/importar_osm_luanda.py
"""

import csv
from pathlib import Path

import httpx

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
# Bounding box da área metropolitana de Luanda (sul, oeste, norte, este).
BBOX_LUANDA = (-9.12, 13.02, -8.70, 13.48)
SAIDA = Path(__file__).parent.parent / "data" / "localidades_luanda.csv"


def main() -> None:
    s, w, n, e = BBOX_LUANDA
    consulta = (
        f"[out:json][timeout:30];"
        f'node["place"~"^(suburb|neighbourhood|quarter)$"]({s},{w},{n},{e});'
        f"out body;"
    )
    resposta = httpx.get(
        OVERPASS_URL,
        params={"data": consulta},
        headers={
            "User-Agent": "AngolaOpenDataAPI/1.1 (+https://github.com/bragadossantos/Open-Data-API)"
        },
        timeout=45.0,
    )
    resposta.raise_for_status()
    elementos = resposta.json().get("elements", [])

    vistos: set[tuple[str, str]] = set()
    linhas: list[dict[str, str | float | int]] = []
    for el in elementos:
        tags = el.get("tags", {})
        nome = str(tags.get("name", "")).strip()
        place = str(tags.get("place", "")).strip()
        if not nome or not place:
            continue
        chave = (nome.casefold(), place)
        if chave in vistos:
            continue
        vistos.add(chave)
        linhas.append(
            {
                "osm_id": f"node/{el['id']}",
                "name": nome,
                "place_type": place,
                "province_code": "LDA",
                "latitude": round(float(el["lat"]), 6),
                "longitude": round(float(el["lon"]), 6),
            }
        )

    linhas.sort(key=lambda r: (str(r["place_type"]), str(r["name"]).casefold()))
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    with SAIDA.open("w", encoding="utf-8", newline="") as ficheiro:
        writer = csv.DictWriter(
            ficheiro,
            fieldnames=["osm_id", "name", "place_type", "province_code", "latitude", "longitude"],
        )
        writer.writeheader()
        writer.writerows(linhas)

    print(f"Guardados {len(linhas)} bairros/localidades em {SAIDA}")


if __name__ == "__main__":
    main()
