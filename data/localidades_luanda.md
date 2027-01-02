# Bairros e localidades de Luanda (Piloto OpenStreetMap)

Este ficheiro contém **173 bairros e localidades** da área metropolitana de Luanda extraídos do **OpenStreetMap** através da Overpass API (`nodes`, `ways` e `relations` com centróide via `out center;`).

## Distribuição por tipo

- `suburb`: 72
- `neighbourhood`: 72
- `village`: 19
- `city_block`: 4
- `quarter`: 3
- `town`: 3

## Atribuição e licença (obrigatório)

- **Fonte:** OpenStreetMap (`type: "openstreetmap"`)
- **Atribuição:** © OpenStreetMap contributors
- **Licença:** **ODbL 1.0** (<https://www.openstreetmap.org/copyright>)
- **Aviso:** trata-se de **dados abertos colaborativos** (não de um diploma oficial do *Diário da República*). Nomes, limites e cobertura podem variar e melhorar ao longo do tempo no próprio OpenStreetMap.

## Como reproduzir / actualizar

```bash
python scripts/importar_osm_luanda.py
```

Bounding box utilizada: `(-9.40, 12.95, -8.65, 13.65)` (`suburb`, `neighbourhood`, `quarter`, `city_block`, `locality`, `town`, `village`).
