# Roadmap e Notas para Futuras Versões

Este documento regista ideias, validações de viabilidade e notas de planeamento rumo à **`v1.0.0`** (prevista para o próximo ano) da **Angola Open Data API**.

> **Princípio orientador:** cada dado deve indicar claramente a sua origem. Dados legais/oficiais citam o diploma do *Diário da República* ou entidade reguladora; dados colaborativos ou de fontes abertas (ex.: OpenStreetMap) devem ter `source.type` (`official`, `openstreetmap`, `community`) e `source.license` explícitos para nunca se misturarem com dados oficiais.

---

## Matriz de validação para a `v1.0.0`

| Domínio / Ideia | Viabilidade | Esforço / Manutenção | Horizonte sugerido |
| --- | --- | --- | --- |
| **Legislação em dados** (índice curado + relações *altera/revoga*) | **Alta** | Baixa | Implementado (`v0.4.0`) |
| **Códigos ISO, moeda, fuso horário, aeroportos e matrículas** | **Alta** | Baixa | Implementado (`v1.1.0`) |
| **Validação estrutural de BI, NIF e Passaporte/MRZ** (*format only*) | **Alta** | Baixa | Implementado (`v0.4.0`) |
| **Conversor/validador NBA ↔ IBAN e dias úteis** | **Alta** | Baixa | Implementado (`v0.4.0`) |
| **Instituições de ensino superior** (instituições, fase 1) | **Alta** | Baixa–Média | Implementado (`v1.1.0`, 71 IES) |
| **Bairros e localidades** (OSM + comunidade, piloto Luanda) | **Média–Alta** | Média | Piloto implementado (`v1.1.0`, 173 locais OSM) |
| **Hospitais públicos de referência** (MINSA) | **Média–Alta** | Baixa | Implementado (`v1.1.0`, 9 unidades) |
| **Serviços públicos (guia do cidadão)** | **Média** | Alta (custos mudam) | Pós-`v1.0.0` (com `last_verified_at`) |
| **Cursos do ensino superior** (fase 2) | **Média** | Alta | Pós-`v1.0.0` |
| **Centros de saúde e farmácias** (contactos e horários) | **Baixa** (como oficial) | Muito alta | Via espelho OSM |
| **Escolas e institutos médios** | **Baixa** (volume/fonte) | Muito alta | Pós-`v1.0.0` |
| **Transportes de Luanda em GTFS** | **Alta (impacto)** | Muito alta (campo) | Projecto companheiro (piloto CFL) |
| **Postos de combustível / POIs** (mapa colaborativo) | **Redundante c/ OSM** | Muito alta | Consumir do OSM (não duplicar) |

---

## Notas detalhadas por domínio

### 1. Economia e legislação

#### Legislação em dados *(prioridade alta)*
- **Ideia:** índice de leis, decretos e avisos com `number`, `date`, `official_gazette`, `subject` e relações (`amends`, `repeals`, `references`).
- **Validação:** encaixe perfeito no ADN da API — resolve directamente a navegação entre diplomas como **Lei n.º 11/18 → altera Lei n.º 10/11** ou **Lei n.º 8/25 → codifica Lei n.º 14/24**.
- **Âmbito realista:** não tentar indexar toda a legislação do país de uma só vez; começar pelos diplomas de referência (os que sustentam a própria API e os mais citados por devs/empresas).

#### Outros dados económicos (candidatos)
- **Salário mínimo nacional** e histórico (Decretos Presidenciais).
- **Fiscalidade e trabalho:** escalões do **IRT**, taxas de **INSS** e **IVA** (AGT / *Diário da República*).
- **Taxas de câmbio:** fora do âmbito até existir fonte oficial pública estável e automatizável.

---

### 2. Educação

#### Instituições de ensino superior *(bom candidato para `v1.0.0`)*
- **Ideia:** universidades e institutos superiores, província, natureza (pública/privada), estado de reconhecimento e cursos. Liga bem à *Kombinu*.
- **Validação:** viável em **duas fases**:
  - **Fase 1 (`v1.0.0`):** lista de instituições reconhecidas com decreto de criação/reconhecimento (fonte: MESCTI / *Diário da República*).
  - **Fase 2 (pós-`v1.0.0`):** catálogo de cursos por instituição (volume e frequência de mudança maiores).

#### Escolas e institutos médios *(pós-`v1.0.0`)*
- **Ideia:** lista com localização e cursos técnicos para orientação vocacional.
- **Validação:** baixa viabilidade inicial pela escala (milhares de escolas) e ausência de dataset aberto centralizado. Se avançar no futuro, começar apenas por institutos médios técnicos de referência (fonte: MED).

---

### 3. Saúde e serviços

#### Unidades de saúde
- **Ideia:** hospitais, centros de saúde e farmácias por município, com contactos e horários (nunca dados de pacientes).
- **Validação:** separar em **duas camadas**:
  - **Hospitais públicos de referência (MINSA):** conjunto pequeno, estável e oficial — viável para `v1.0.0`.
  - **Centros de saúde e farmácias (horários/contactos):** mudam com frequência; melhor usar espelho filtrado do OpenStreetMap (com atribuição ODbL) do que prometer como registo oficial.

#### Serviços públicos — guia do cidadão *(pós-`v1.0.0`)*
- **Ideia:** documentos necessários, custos e locais para BI, passaporte, registo de empresa ou carta de condução.
- **Validação:** muito útil, mas **arriscado se ficar desactualizado** (taxas e emolumentos alteram-se por despacho/decreto). Requisito obrigatório antes de incluir: campos `last_verified_at` e `source` oficial em cada serviço + processo ágil de correcção via issue `dado-errado`.

---

### 4. Moradas, transportes e cidade

#### Bairros, localidades e coordenadas *(piloto para `v1.0.0`)*
- **Ideia:** bairros e localidades dentro dos municípios com `latitude` e `longitude` (OpenStreetMap + comunidade).
- **Validação:** alto valor prático para formulários e entregas.
- **Cuidados obrigatórios:**
  1. Separar explicitamente origem oficial (`Lei n.º 8/25`) de `openstreetmap` / `community`.
  2. Cumprir licença **ODbL** (*© OpenStreetMap contributors* + *share-alike*).
  3. Cobertura desigual (melhor em Luanda, Benguela, Huambo e Lobito).
- **Plano por fases:** piloto com Luanda → rotas `/v1/localities` → expansão progressiva com validação de PRs.

#### Transportes de Luanda em GTFS *(projecto companheiro)*
- **Ideia:** rotas e paragens de autocarros e comboio no formato padrão **GTFS** (legível por Google Maps e apps de mobilidade).
- **Validação:** impacto enorme, mas fora do formato simples da API REST (exige `shapes.txt`, `stop_times.txt`, `calendar.txt`, validação GTFS e levantamento de campo). Recomendado como **repositório companheiro**, começando por um piloto viável como o **Caminho de Ferro de Luanda (CFL)**.

#### Postos de combustível e pontos de interesse *(não duplicar OSM)*
- **Ideia:** mapa colaborativo com validação da comunidade.
- **Validação:** **não vale a pena construir do zero** — o OpenStreetMap já cumpre esse papel. Se for necessário na API, contribuir directamente no OSM e expor apenas um espelho filtrado com atribuição ODbL.

---

### 5. Validação estrutural de documentos (`v0.4.0` — sem dados pessoais)

- **Conformidade legal (Lei n.º 22/11 — Protecção de Dados Pessoais):**
  - A API **não** consulta bases do MINJUSDH/DNIC nem do SME, **não** devolve nome ou dados de titulares e **não** armazena nenhum número enviado.
  - A resposta deve incluir explicitamente `"verification_scope": "format_only"` (não substitui verificação oficial/KYC).
- **Bilhete de Identidade (`GET /v1/documents/validate-bi?number=...`):**
  - Estrutura de **14 caracteres**: `9 dígitos + 2 letras (sigla provincial) + 3 dígitos (conservatória/posto)` — ex.: `005404692BO043`.
  - **Siglas de 2 letras das 18 províncias antigas (confirmadas):**
    - `BO` (Bengo), `BA` (Benguela), `BE` (Bié), `CA` (Cabinda), `CC` (Cuando Cubango), `KN` (Cuanza-Norte), `KS` (Cuanza-Sul), `CN` (Cunene), `HO` (Huambo), `HA` (Huíla), `LA` (Luanda), `LN` (Lunda-Norte), `LS` (Lunda-Sul), `ME` (Malanje), `MO` (Moxico), `NE` (Namibe), `UE` (Uíge), `ZA` (Zaire).
  - **Pendentes de confirmação (Lei n.º 14/24):** ainda sem confirmação pública das siglas de 2 letras no BI físico para **Icolo e Bengo** (`IBE`), **Moxico Leste** (`MLE`), **Cuando** (`CDO`) e eventual alteração de **Cubango** (`CGO`). Até lá, validar o padrão `\d{9}[A-Z]{2}\d{3}` sem rejeitar falsos negativos para as novas províncias.
  - **Nota:** as **21 siglas de 3 letras** da **Lei n.º 8/25** já estão confirmadas em [`data/provincias.csv`](data/provincias.csv) (`CDA`, `ZRE`, `UGE`, `BGO`, `LDA`, `IBE`, `CNO`, `CSU`, `MJE`, `LNO`, `LSU`, `MCO`, `MLE`, `BIE`, `HBO`, `BLA`, `NBE`, `HLA`, `CNE`, `CGO`, `CDO`).
- **NIF (`GET /v1/documents/validate-nif?nif=...`):**
  - *Decreto Executivo n.º 366/17 (AGT)* — pessoa colectiva (empresa): **10 dígitos numéricos** começando por `5`; pessoa singular: **14 caracteres** no mesmo padrão do BI.
- **Conversor e validador NBA ↔ IBAN (`GET /v1/banks/validate-nba?nba=...`):**
  - Valida os **21 dígitos** domésticos (NBA/NIB) e calcula os dígitos de controlo ISO 7064 Mod 97-10 para devolver o IBAN angolano correspondente (25 caracteres), reutilizando `app/bancos.py`.
- **Dias úteis (`GET /v1/holidays/is-working-day` e `GET /v1/holidays/working-days`):**
  - Indica se uma data é dia útil e conta dias úteis, fins de semana, feriados e pontes num intervalo, reutilizando `app/feriados.py`.
- **Passaporte e MRZ (`GET /v1/documents/validate-passport?number=...`):**
  - Valida o padrão visual do passaporte ordinário angolano (1–2 letras + 7 dígitos, ex.: `N` + 7 dígitos).
  - Opcionalmente aceita as 2 linhas **MRZ** (norma **ICAO Doc 9303 TD3**, 2×44 caracteres) para validar matematicamente os dígitos de controlo (número, data de nascimento, validade e composto) e o código emissor `AGO`.

---

### 6. Referências rápidas de baixa manutenção

- **Códigos de Angola:** ISO 3166-1 (`AO` / `AGO` / `024`), ISO 3166-2 por província, moeda (`AOA` / `Kz` / `973`), fuso horário (`Africa/Luanda`, `UTC+1`).
- **Matrículas automóveis:** siglas provinciais.
- **Aeroportos (IATA / ICAO):** código, nome, província/município e coordenadas (ex.: `LAD`/`FNLU`, `NBJ`/`FNBJ`, `SDD`/`FNUB`).

---

## Melhorias técnicas concluídas na `v1.0.0`

- **Cache HTTP:** cabeçalho `Cache-Control: public, max-age=3600` nas respostas `GET 200` de `/v1/`.
- **Estabilização do contrato `v1.0.0`:** contrato `/v1` em inglês congelado e publicado.

## Melhorias técnicas futuras (pós-`v1.0.0`)

- **Rate limiting** na camada de proxy/CDN caso o tráfego público cresça.
- **CI remoto:** reactivar o check `verificar` no GitHub Actions quando a facturação da conta estiver regularizada.
