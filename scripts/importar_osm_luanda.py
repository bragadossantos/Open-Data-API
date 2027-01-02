"""Importa bairros e localidades de Luanda a partir do OpenStreetMap (Overpass API).

Inclui nodes, ways e relations (com centróide via `out center;`) para maior cobertura.
Licença dos dados obtidos: ODbL 1.0 (© OpenStreetMap contributors).
Uso:
    python scripts/importar_osm_luanda.py
"""

import csv
from pathlib import Path

import httpx

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
# Bounding box alargada da província/área metropolitana de Luanda (sul, oeste, norte, este).
BBOX_LUANDA = (-9.40, 12.95, -8.65, 13.65)
PLACE_TYPES = "suburb|neighbourhood|quarter|city_block|locality|town|village"
SAIDA = Path(__file__).parent.parent / "data" / "localidades_luanda.csv"


def main() -> None:
    s, w, n, e = BBOX_LUANDA
    consulta = (
        f'[out:json][timeout:60];nwr["place"~"^({PLACE_TYPES})$"]({s},{w},{n},{e});out center;'
    )
    resposta = httpx.get(
        OVERPASS_URL,
        params={"data": consulta},
        headers={
            "User-Agent": "AngolaOpenDataAPI/1.1 (+https://github.com/bragadossantos/Open-Data-API)"
        },
        timeout=75.0,
    )
    resposta.raise_for_status()
    elementos = resposta.json().get("elements", [])

    vistos: set[tuple[str, str]] = set()
    linhas: list[dict[str, str | float | int]] = []
    for el in elementos:
        tags = el.get("tags", {})
        nome = str(tags.get("name", "")).strip()
        place = str(tags.get("place", "")).strip()
        lat = el.get("lat") if "lat" in el else el.get("center", {}).get("lat")
        lon = el.get("lon") if "lon" in el else el.get("center", {}).get("lon")
        if not nome or not place or lat is None or lon is None:
            continue
        chave = (nome.casefold(), place)
        if chave in vistos:
            continue
        vistos.add(chave)
        linhas.append(
            {
                "osm_id": f"{el['type']}/{el['id']}",
                "name": nome,
                "place_type": place,
                "province_code": "LDA",
                "latitude": round(float(lat), 6),
                "longitude": round(float(lon), 6),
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

    contagens: dict[str, int] = {}
    for linha in linhas:
        pt = str(linha["place_type"])
        contagens[pt] = contagens.get(pt, 0) + 1
    print(f"Guardados {len(linhas)} bairros/localidades em {SAIDA}")
    for k, v in sorted(contagens.items()):
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
