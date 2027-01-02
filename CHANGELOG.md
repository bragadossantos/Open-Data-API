# Changelog

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/) e o projeto usa [versionamento semântico](https://semver.org/lang/pt-BR/).

## [Por publicar]

## [1.2.1] - 2027-01-02

### Corrigido

- Adicionada a rota raiz `GET /` com informações gerais e links da API (`/docs`, `/redoc`, `/openapi.json`, `/health` e `/v1/*`), evitando `{"detail": "Not Found"}` ao abrir o URL base.

## [1.2.0] - 2027-01-02

### Alterado

- Bairros e localidades (OpenStreetMap `ODbL-1.0`) expandidos de **173** (apenas Luanda) para **417** em **14 províncias** (`data/localidades.csv` e `scripts/importar_osm_angola.py`).

## [1.1.0] - 2027-01-02

### Adicionado

- Piloto de bairros e localidades de Luanda via OpenStreetMap (ODbL 1.0): `data/localidades_luanda.csv` (173 registos de `nodes`, `ways` e `relations` com coordenadas), script reprodutível `scripts/importar_osm_luanda.py` e rota `GET /v1/localities`.
- Matrículas automóveis (Decreto Presidencial n.º 202/16): `data/matriculas.csv`, `GET /v1/vehicles/plate-codes` e `GET /v1/vehicles/validate-plate` (formatos actual `LDA-00-00-AA` e legado `LD-00-00-AA`).
- Instituições de ensino superior — fase 1 (MESCTI / INAGBE): `data/universidades.csv`, `GET /v1/universities` e `GET /v1/universities/{acronym}` (71 instituições públicas e privadas, incluindo ISCEDs, institutos superiores politécnicos provinciais e as 43 IES do comunicado do INAGBE de 22 de Dezembro de 2026).
- Hospitais públicos de referência (MINSA, dados estritamente institucionais): `data/hospitais.csv`, `GET /v1/hospitals` e `GET /v1/hospitals/{hospital_id}`.

## [1.0.0] - 2027-01-02

### Estabilidade e desempenho

- Primeira versão estável (`1.0.0`) congelando o contrato REST `/v1` em inglês (valores oficiais e documentação em português).
- Adicionado cabeçalho HTTP `Cache-Control: public, max-age=3600` nas respostas `GET 200` de `/v1/` para reduzir latência e uso de base de dados.

## [0.4.0] - 2027-01-02

### Adicionado

- Dados de referência rápida de Angola (`GET /v1/country`) com códigos ISO 3166-1, moeda (`AOA`/`Kz`), fuso horário (`Africa/Luanda`), indicativo e TLD, e aeroportos comerciais (`data/aeroportos.csv`, `GET /v1/airports` e `GET /v1/airports/{code}`).
- Legislação em dados (`data/legislacao.csv`): rotas `GET /v1/legislation` e `GET /v1/legislation/{diploma_id}` com estado (`active`/`repealed`) e relações (`amends`, `repeals`, `references`).
- Validadores estruturais de documentos (`format_only`, em conformidade com a Lei n.º 22/11): `GET /v1/documents/validate-bi`, `GET /v1/documents/validate-nif` (Decreto Presidencial n.º 245/21, que revogou o DE n.º 366/17) e `GET /v1/documents/validate-passport` (com suporte opcional a MRZ ICAO Doc 9303 TD3).
- Validação e conversão NBA → IBAN em `GET /v1/banks/validate-nba`.
- Cálculo de dias úteis (descontando fins de semana, feriados e pontes da Lei n.º 11/18) em `GET /v1/holidays/is-working-day` e `GET /v1/holidays/working-days`.

## [0.3.0] - 2026-12-31

### Alterado

- **Breaking:** endpoints, parâmetros de consulta e chaves JSON (entrada e saída) padronizados em inglês (`/v1/provinces`, `/v1/municipalities`, `/v1/communes`, `/v1/holidays`, `/v1/banks`, `/v1/phones`), mantendo os valores oficiais e a documentação em português.

## [0.2.0] - 2026-12-30

### Adicionado

- Bancos comerciais autorizados pelo BNA (`data/bancos.csv`), rotas `/v1/bancos`, `/v1/bancos/{identificador}` e validação de IBAN angolano (25 caracteres, ISO 7064 Mod 97-10) em `/v1/bancos/validar-iban`.
- Prefixos telefónicos do Plano Nacional de Numeração do INACOM (`data/prefixos_telefone.csv`), rotas `/v1/telefones/prefixos` e validação E.164 (`+244` + 9 dígitos) em `/v1/telefones/validar`.
- Endpoint leve `GET /ping` sem acesso à base de dados e configuração de deploy para Render + Neon (`render.yaml`, CORS público).

## [0.1.0] - 2026-12-30

### Adicionado

- Rotas `/v1/feriados` e `/v1/feriados/{ano}` com filtro por tipo (`feriado`, `ponte`, `celebracao`), dia da semana e fonte oficial (Lei n.º 11/18).
- Rotas `/v1` para a divisão político-administrativa: províncias, municípios e comunas com pesquisa normalizada, paginação e fonte oficial.
- Base da API com FastAPI, PostgreSQL, migrações Alembic, script `seed`, `/health` e Docker Compose.
- Estrutura do repositório: licença, guia de contribuição, modelos de issue e de Pull Request, e CI.
- Regras dos feriados, pontes e datas de celebração nacional (Lei n.º 11/18), a partir de 2019.
- Dados da divisão político-administrativa: 21 províncias, 326 municípios e 378 comunas.
