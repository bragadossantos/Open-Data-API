# Bairros e localidades de Luanda (Piloto OpenStreetMap)

Este ficheiro contém **120 bairros e localidades** da área metropolitana de Luanda extraídos do **OpenStreetMap** através da Overpass API.

## Atribuição e licença (obrigatório)

- **Fonte:** OpenStreetMap (`type: "openstreetmap"`)
- **Atribuição:** © OpenStreetMap contributors
- **Licença:** **ODbL 1.0** (<https://www.openstreetmap.org/copyright>)
- **Aviso:** trata-se de **dados abertos colaborativos** (não de um diploma oficial do *Diário da República*). Nomes, limites e cobertura podem variar e melhorar ao longo do tempo no próprio OpenStreetMap.

## Como reproduzir / actualizar

```bash
python scripts/importar_osm_luanda.py
```

Bounding box utilizada: `(-9.12, 13.02, -8.70, 13.48)` (`suburb`, `neighbourhood`, `quarter`).
