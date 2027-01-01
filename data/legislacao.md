# Legislação em dados

Índice curado de diplomas legais e normativos de Angola que sustentam os dados da **Angola Open Data API** e referências frequentes para desenvolvedores.

## Convenções

- `id`: identificador estável em minúsculas (ex.: `lei-11-18`, `dp-245-21`).
- `kind`: `lei`, `decreto_presidencial`, `decreto_executivo`, `aviso`.
- `status`: `active` (em vigor) ou `repealed` (revogado).
- Relações (`amends`, `repeals`, `references`): IDs separados por `;` quando houver mais de um.
- Campos deixados em branco indicam que o dado ainda não foi confirmado directamente na edição do *Diário da República* (por exemplo, número da Série/edição do `dp-245-21` e data exacta do `aviso-bna-06-15`).

## Nota de auditoria

Ao indexar os diplomas do NIF confirmou-se que o **Decreto Executivo n.º 366/17** (de 27 de Julho, DR I Série n.º 126) foi revogado pelo **Decreto Presidencial n.º 245/21** (de 4 de Outubro).
