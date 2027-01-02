# Bairros e localidades de Angola (OpenStreetMap)

Este ficheiro contém **417 bairros e localidades** em **14 províncias** de Angola, extraídos do **OpenStreetMap** através da Overpass API (`nodes`, `ways` e `relations` com centróide via `out center;`).

## Cobertura por província

- `LDA` (Luanda): **173**
- `HBO` (Huambo): **61**
- `HLA` (Huíla / Lubango): **59**
- `BLA` (Benguela / Lobito / Catumbela): **31**
- `CGO` (Cubango / Menongue): **27**
- `CDA` (Cabinda): **26**
- `NBE` (Namibe / Moçâmedes): **15**
- `BIE` (Bié / Cuito): **9**
- `ZRE` (Zaire / Soyo / Mbanza Kongo): **8**
- `LNO` (Lunda-Norte / Dundo): **2**
- `LSU` (Lunda-Sul / Saurimo): **2**
- `UGE` (Uíge): **2**
- `MCO` (Moxico / Luena): **1**
- `MJE` (Malanje): **1**

## Uso em formulários

Recomendado para campos de **autocomplete / combobox** (`GET /v1/localities?province=LDA&q=alv`). Como a cobertura colaborativa varia entre províncias e bairros novos podem ainda não constar no OSM, **não bloqueie** o utilizador numa lista fechada (`<select>`) — permita sempre digitação manual.

## Atribuição e licença (obrigatório)

- **Fonte:** OpenStreetMap (`type: "openstreetmap"`)
- **Atribuição:** © OpenStreetMap contributors
- **Licença:** **ODbL 1.0** (<https://www.openstreetmap.org/copyright>)
- **Aviso:** dados abertos colaborativos, separados dos diplomas oficiais do *Diário da República*.

## Reproduzir / actualizar

```bash
python scripts/importar_osm_angola.py
```
