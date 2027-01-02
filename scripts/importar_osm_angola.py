"""Importa bairros e localidades das principais províncias de Angola via Overpass API.

Reaproveita `data/localidades_luanda.csv` para `LDA` e consulta as áreas urbanas principais
das outras províncias no OpenStreetMap (ODbL 1.0, © OpenStreetMap contributors).
Uso:
    python scripts/importar_osm_angola.py
"""

import csv
import time
from pathlib import Path

import httpx

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
PLACE_TYPES = "suburb|neighbourhood|quarter|city_block|locality|town|village"
RAIZ = Path(__file__).parent.parent
LUANDA_CSV = RAIZ / "data" / "localidades_luanda.csv"
SAIDA = RAIZ / "data" / "localidades.csv"

# (province_code, (south, west, north, east)) para os principais polos urbanos provinciais.
BBOXES: list[tuple[str, tuple[float, float, float, float]]] = [
    ("BLA", (-12.70, 13.30, -12.25, 13.68)),  # Benguela / Lobito / Catumbela
    ("HBO", (-12.90, 15.62, -12.66, 15.88)),  # Huambo
    ("HLA", (-15.05, 13.38, -14.80, 13.62)),  # Lubango
    ("CDA", (-5.72, 12.10, -5.45, 12.35)),  # Cabinda
    ("NBE", (-15.32, 12.05, -15.10, 12.25)),  # Moçâmedes
    ("UGE", (-7.72, 14.95, -7.52, 15.18)),  # Uíge
    ("MJE", (-9.65, 16.25, -9.45, 16.45)),  # Malanje
    ("BIE", (-12.50, 16.84, -12.30, 17.05)),  # Cuito
    ("ZRE", (-6.35, 12.25, -6.05, 12.50)),  # Soyo
    ("ZRE", (-6.36, 14.15, -6.16, 14.35)),  # Mbanza Kongo
    ("LNO", (-7.50, 20.72, -7.30, 20.95)),  # Dundo
    ("LSU", (-9.76, 20.28, -9.56, 20.52)),  # Saurimo
    ("MCO", (-11.88, 19.80, -11.68, 20.02)),  # Luena
    ("CGO", (-14.76, 17.58, -14.56, 17.80)),  # Menongue
]


def _consultar_bbox(
    client: httpx.Client,
    prov: str,
    bbox: tuple[float, float, float, float],
) -> list[dict[str, str | float]]:
    s, w, n, e = bbox
    consulta = (
        f'[out:json][timeout:45];nwr["place"~"^({PLACE_TYPES})$"]({s},{w},{n},{e});out center;'
    )
    resposta = client.get(OVERPASS_URL, params={"data": consulta})
    resposta.raise_for_status()
    elementos = resposta.json().get("elements", [])
    resultado: list[dict[str, str | float]] = []
    for el in elementos:
        tags = el.get("tags", {})
        nome = str(tags.get("name", "")).strip()
        place = str(tags.get("place", "")).strip()
        lat = el.get("lat") if "lat" in el else el.get("center", {}).get("lat")
        lon = el.get("lon") if "lon" in el else el.get("center", {}).get("lon")
        if not nome or not place or lat is None or lon is None:
            continue
        resultado.append(
            {
                "osm_id": f"{el['type']}/{el['id']}",
                "name": nome,
                "place_type": place,
                "province_code": prov,
                "latitude": round(float(lat), 6),
                "longitude": round(float(lon), 6),
            }
        )
    return resultado


def main() -> None:
    linhas: list[dict[str, str | float]] = []
    vistos: set[tuple[str, str, str]] = set()

    if LUANDA_CSV.exists():
        with LUANDA_CSV.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                chave = (row["province_code"], row["name"].casefold(), row["place_type"])
                if chave not in vistos:
                    vistos.add(chave)
                    linhas.append(
                        {
                            "osm_id": row["osm_id"],
                            "name": row["name"],
                            "place_type": row["place_type"],
                            "province_code": row["province_code"],
                            "latitude": float(row["latitude"]),
                            "longitude": float(row["longitude"]),
                        }
                    )

    headers = {
        "User-Agent": "AngolaOpenDataAPI/1.2 (+https://github.com/bragadossantos/Open-Data-API)"
    }
    with httpx.Client(headers=headers, timeout=60.0) as client:
        for prov, bbox in BBOXES:
            try:
                encontrados = _consultar_bbox(client, prov, bbox)
                novos = 0
                for item in encontrados:
                    chave = (
                        str(item["province_code"]),
                        str(item["name"]).casefold(),
                        str(item["place_type"]),
                    )
                    if chave not in vistos:
                        vistos.add(chave)
                        linhas.append(item)
                        novos += 1
                print(f"  {prov} {bbox}: +{novos}")
            except Exception as erro:  # noqa: BLE001
                print(f"  {prov} {bbox}: erro ({erro})")
            time.sleep(1.2)

    linhas.sort(
        key=lambda r: (str(r["province_code"]), str(r["place_type"]), str(r["name"]).casefold())
    )
    with SAIDA.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["osm_id", "name", "place_type", "province_code", "latitude", "longitude"],
        )
        writer.writeheader()
        writer.writerows(linhas)

    por_prov: dict[str, int] = {}
    for row in linhas:
        pc = str(row["province_code"])
        por_prov[pc] = por_prov.get(pc, 0) + 1
    print(f"\nTotal guardado em {SAIDA}: {len(linhas)} localidades em {len(por_prov)} províncias")
    for k, v in sorted(por_prov.items()):
        print(f"  - {k}: {v}")


if __name__ == "__main__":
    main()
