# Dados de referência

## Divisão político-administrativa

| Ficheiro | Linhas | Fonte |
| --- | --- | --- |
| `provincias.csv` | 21 | Códigos e nomes: Lei n.º 8/25. Sedes: Lei n.º 14/24, art. 2.º, n.º 3 |
| `municipios.csv` | 326 | Lei n.º 8/25, anexo |
| `comunas.csv` | 378 | Lei n.º 8/25, anexo |

- **Lei n.º 8/25, de 16 de Setembro**: Diário da República, I Série, n.º 176.
- **Lei n.º 14/24, de 5 de Setembro**: Diário da República, I Série, n.º 171 (sedes nas páginas 9800 e 9801).

A coluna `pagina` é a página do Diário da República onde a linha aparece no anexo da Lei n.º 8/25.

### Códigos

| Unidade | Formato | Exemplo |
| --- | --- | --- |
| Província | sigla oficial | `CDA` |
| Município | número da província + número do município | `0102` |
| Comuna | código alfanumérico oficial completo | `AOCDA010201` |

Municípios sem comunas aparecem na lei com a comuna `00`. Não são incluídos em `comunas.csv`.

### Como foi transcrito

O anexo oficial é uma digitalização, por isso foi transcrito à vista e comparado, código a código,
com a [versão em texto do angolex](https://www.angolex.com/paginas/leis/lei-sobre-a-codificacao-das-unidades-territoriais-8a-25a.html).
Onde os dois divergiam, vale a imagem do Diário da República.

Os nomes mantêm a grafia do anexo (por exemplo, `Vila Flôr`, `Quilombo quía Puto`, `Cuilo`).
A única normalização é retirar os espaços à volta do hífen (`Cuanza - Norte` passa a `Cuanza-Norte`).

Os nomes de municípios e comunas ainda não foram comparados com os quadros da Lei n.º 14/24.

## Corrigir um dado

Vê o [CONTRIBUTING](../CONTRIBUTING.md): indica a lei e a página.
