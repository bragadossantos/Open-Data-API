# Matrículas automóveis de Angola

Referência: **Decreto Presidencial n.º 202/16** (sistema de matrículas de veículos automóveis).

## Formatos suportados

- **Formato actual (3 letras):** `LDA-00-00-AA` (sigla provincial de 3 letras + 2 dígitos + 2 dígitos + 2 letras).
- **Formato legado (2 letras):** `LD-00-00-AA` (sigla provincial de 2 letras + 2 dígitos + 2 dígitos + 2 letras).

## Notas

- `CC`/`CCU` reflecte a distribuição anterior à divisão do Cuando Cubango em **Cubango** (`CGO`) e **Cuando** (`CDO`) pela Lei n.º 14/24.
- Novas províncias da Lei n.º 14/24 (`IBE`, `MLE`, `CDO`) ainda não constam de tabela consolidada no Decreto Presidencial n.º 202/16; o validador aceita o padrão estrutural `^[A-Z]{2,3}-\d{2}-\d{2}-[A-Z]{2}$` marcando `code_confirmed`.
