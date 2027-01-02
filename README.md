# Angola Open Data API

API pública e gratuita com dados de referência de Angola — **divisão político-administrativa**, **feriados nacionais**, **bancos/IBAN** e **prefixos telefónicos** — onde cada dado indica a fonte oficial.

- **API pública:** <https://angola-open-data-api.onrender.com>
- **Versão actual:** `1.1.0` (contrato `/v1` estável)
- **Documentação interactiva (Swagger UI):** <https://angola-open-data-api.onrender.com/docs>
- **Especificação OpenAPI:** <https://angola-open-data-api.onrender.com/openapi.json>
- **ReDoc:** <https://angola-open-data-api.onrender.com/redoc>
- **Licença:** [MIT](LICENSE)

> **Convenção da API:** endpoints, parâmetros de consulta e chaves JSON estão em **inglês**; os valores oficiais (nomes, diplomas, dias da semana) e a documentação do repositório estão em **português**.

> Nota: no plano gratuito do Render, após 15 minutos sem pedidos, o primeiro pedido pode demorar ~50–60 segundos enquanto o serviço acorda.

---

## O que a API disponibiliza

| Conjunto de dados | Volume | Fonte oficial |
| --- | --- | --- |
| Províncias | 21 | Lei n.º 8/25, de 16 de Setembro (DR I Série, n.º 176); sedes: Lei n.º 14/24, de 5 de Setembro (DR I Série, n.º 171) |
| Municípios | 326 | Lei n.º 8/25, anexo |
| Comunas | 378 | Lei n.º 8/25, anexo |
| Feriados, pontes e celebrações | 12 feriados + 8 celebrações/ano (desde 2019) | Lei n.º 11/18, de 28 de Setembro (DR I Série, n.º 147, pp. 4659–4660) |
| Bancos comerciais e IBAN | 21 instituições autorizadas | Banco Nacional de Angola (BNA) — Aviso n.º 06/2015 |
| Prefixos telefónicos | Fixos por província e séries móveis | INACOM — Plano Nacional de Numeração (PNN) |

Mais detalhes sobre os ficheiros de origem e critérios de transcrição em [`data/README.md`](data/README.md), [`data/feriados.md`](data/feriados.md), [`data/bancos.md`](data/bancos.md) e [`data/prefixos_telefone.md`](data/prefixos_telefone.md).

---

## Correr localmente

### Com Docker (recomendado)

```bash
docker compose up --build
```

Este comando:
1. Sobe o PostgreSQL 17.
2. Executa as migrações Alembic (`alembic upgrade head`).
3. Carrega os CSV de `data/` na base de dados (`python -m app.seed`).
4. Inicia a API em <http://localhost:8000>.

Se a porta `8000` ou `5433` estiverem ocupadas:

```bash
API_PORT=8080 DB_PORT=5434 docker compose up --build
```

### Sem Docker (desenvolvimento)

Requisitos: Python 3.12+ e uma instância PostgreSQL (ou SQLite apenas para testes).

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
cp .env.example .env       # Ajustar DATABASE_URL se necessário
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload
```

---

## Publicar no Render + Neon

O repositório inclui um [`render.yaml`](render.yaml) pronto para deploy com Docker (plano gratuito).

1. Cria uma base de dados PostgreSQL no [Neon](https://neon.tech) e copia a string de ligação (**com o prefixo `postgresql+psycopg://`**).
2. No [Render](https://render.com), escolhe **New → Blueprint** e selecciona este repositório (`main`).
3. Define a variável de ambiente `DATABASE_URL` com a string do Neon.
4. O Render faz o build da imagem Docker, corre as migrações e o `seed`, e verifica `/health`.

---

## Referência de rotas

### Estado do serviço

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/ping` | Resposta leve sem aceder à base de dados (`{"status": "ok"}`). |
| `GET` | `/health` | Estado da API e da ligação à base de dados (`200` ou `503`). |

### Divisão político-administrativa (`/v1`)

Todos os códigos de província e comuna aceitam maiúsculas ou minúsculas (ex.: `uge` ou `UGE`). A pesquisa `?q=` ignora maiúsculas e acentos (`uige` encontra `Uíge`).

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/provinces` | `q` | Lista as 21 províncias por ordem oficial. |
| `GET` | `/v1/provinces/{code}` | — | Detalhe da província, incluindo `headquarters` e `source`. |
| `GET` | `/v1/provinces/{code}/municipalities` | `q` | Municípios pertencentes à província. |
| `GET` | `/v1/municipalities` | `province`, `q`, `limit` (1–500, def. 50), `offset` (def. 0) | Lista paginada de municípios. |
| `GET` | `/v1/municipalities/{code}` | — | Detalhe de um município pelo código oficial (ex.: `0102`). |
| `GET` | `/v1/municipalities/{code}/communes` | `q` | Comunas pertencentes ao município. |
| `GET` | `/v1/communes` | `municipality`, `province`, `q`, `limit` (1–500, def. 50), `offset` (def. 0) | Lista paginada de comunas. |
| `GET` | `/v1/communes/{code}` | — | Detalhe de uma comuna pelo código oficial (ex.: `AOCDA010201`). |

### Feriados (`/v1`)

Calculados a partir de `2019` com base na Lei n.º 11/18. Anos anteriores a `2019` devolvem `422`.

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/holidays` | `year` (def. ano actual, ≥ 2019), `type` (`holiday`, `bridge`, `observance`) | Feriados, pontes e celebrações do ano. |
| `GET` | `/v1/holidays/{year}` | `type` (`holiday`, `bridge`, `observance`) | Mesmo resultado, com o ano no caminho. |
| `GET` | `/v1/holidays/is-working-day` | `date` (`YYYY-MM-DD`) | Indica se uma data é dia útil (desconta fins de semana, feriados e pontes). |
| `GET` | `/v1/holidays/working-days` | `start`, `end` (`YYYY-MM-DD`) | Conta dias úteis, fins de semana, feriados e pontes num intervalo (máx. 5 anos). |

### Bancos, NBA e IBAN (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/banks` | `q` | Lista bancos comerciais licenciados pelo BNA (`code`, `acronym`, `name`, `iban_prefix`, `swift`). |
| `GET` | `/v1/banks/validate-iban` | `iban` | Valida IBAN angolano (25 caracteres, ISO 7064 Mod 97-10) e identifica o banco. |
| `GET` | `/v1/banks/validate-nba` | `nba` | Valida NBA/NIB (21 dígitos) e converte para o IBAN correspondente. |
| `GET` | `/v1/banks/{identifier}` | — | Detalhe de um banco pelo código BNA (ex.: `0040`) ou sigla (ex.: `BAI`). |

### Documentos — validação estrutural (`/v1/documents`)

> Apenas validação de formato (`"verification_scope": "format_only"`), sem consulta a bases do Estado nem armazenamento de dados pessoais (Lei n.º 22/11).

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/documents/validate-bi` | `number` | Valida a estrutura de 14 caracteres do BI angolano. |
| `GET` | `/v1/documents/validate-nif` | `nif` | Valida NIF angolano (10 dígitos empresa ou 14 caracteres singular). |
| `GET` | `/v1/documents/validate-passport` | `number`, `mrz_line1`, `mrz_line2` | Valida padrão do passaporte e, opcionalmente, MRZ (ICAO Doc 9303 TD3). |

### Legislação em dados (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/legislation` | `topic`, `status` (`active`, `repealed`), `q` | Índice curado de diplomas legais e relações (`amends`, `repeals`, `references`). |
| `GET` | `/v1/legislation/{diploma_id}` | — | Detalhe de um diploma (ex.: `lei-11-18`, `dp-245-21`). |

### País e aeroportos (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/country` | — | Códigos ISO 3166-1 (`AO`/`AGO`/`024`), moeda (`AOA`/`Kz`), fuso horário (`Africa/Luanda`), indicativo e TLD. |
| `GET` | `/v1/airports` | `province`, `q` | Lista os 14 principais aeroportos comerciais com códigos IATA/ICAO e coordenadas. |
| `GET` | `/v1/airports/{code}` | — | Detalhe de um aeroporto por código IATA (ex.: `LAD`) ou ICAO (ex.: `FNLU`). |

### Veículos / matrículas (`/v1/vehicles`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/vehicles/plate-codes` | `q` | Siglas provinciais de matrículas (Decreto Presidencial n.º 202/16). |
| `GET` | `/v1/vehicles/validate-plate` | `plate` | Valida matrícula actual (`LDA-00-00-AA`) ou legada (`LD-00-00-AA`). |

### Ensino superior (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/universities` | `ownership` (`public`/`private`), `province`, `q` | Lista 71 instituições de ensino superior (MESCTI / INAGBE — fase 1). |
| `GET` | `/v1/universities/{acronym}` | — | Detalhe de uma instituição pela sigla (ex.: `UAN`, `UCAN`). |

### Saúde — hospitais de referência (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/hospitals` | `level` (`tertiary`/`general`/`specialized`), `province`, `q` | Hospitais públicos de referência (MINSA, sem dados pessoais). |
| `GET` | `/v1/hospitals/{hospital_id}` | — | Detalhe de um hospital pelo identificador. |

### Bairros e localidades — piloto OpenStreetMap (`/v1`)

> Dados abertos colaborativos (© OpenStreetMap contributors, licença **ODbL-1.0**), separados dos dados oficiais do *Diário da República*.

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/localities` | `province`, `place_type`, `q`, `limit`, `offset` | Lista 417 bairros e localidades em 14 províncias com `latitude` e `longitude`. |

### Telefones (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/phones/prefixes` | `type` (`fixed`, `mobile`), `q` | Lista prefixos do Plano Nacional de Numeração (INACOM). |
| `GET` | `/v1/phones/validate` | `number` | Valida e classifica um número angolano (`+244` + 9 dígitos E.164). |

---

## Exemplos de utilização

### Pesquisar uma província sem acentos

```bash
curl "https://angola-open-data-api.onrender.com/v1/provinces?q=uige"
```

```json
[
  {
    "code": "UGE",
    "number": "03",
    "name": "Uíge",
    "headquarters_code": "0314",
    "headquarters": "Uíge",
    "source": {
      "act": "Lei n.º 8/25, de 16 de Setembro",
      "official_gazette": "I Série, n.º 176",
      "page": 20316
    }
  }
]
```

### Listar municípios com paginação e filtro

```bash
curl "https://angola-open-data-api.onrender.com/v1/municipalities?province=UGE&limit=2&offset=0"
```

```json
{
  "total": 23,
  "limit": 2,
  "offset": 0,
  "items": [
    {
      "code": "0301",
      "province_code": "UGE",
      "name": "Dange Quitexe",
      "source": {
        "act": "Lei n.º 8/25, de 16 de Setembro",
        "official_gazette": "I Série, n.º 176",
        "page": 20316
      }
    }
  ]
}
```

### Obter apenas as pontes de um ano

```bash
curl "https://angola-open-data-api.onrender.com/v1/holidays/2027?type=bridge"
```

```json
{
  "year": 2027,
  "source": {
    "act": "Lei n.º 11/18, de 28 de Setembro",
    "official_gazette": "I Série, n.º 147",
    "pages": "4659-4660"
  },
  "days": [
    {
      "date": "2027-02-05",
      "name": "Dia do Início da Luta Armada de Libertação Nacional (ponte)",
      "type": "bridge",
      "weekday": "sexta-feira"
    }
  ]
}
```

### Validar um IBAN angolano

```bash
curl "https://angola-open-data-api.onrender.com/v1/banks/validate-iban?iban=AO06004400006729503010102"
```

```json
{
  "iban": "AO06004400006729503010102",
  "valid": true,
  "reason": null,
  "bank_code": "0044",
  "branch_code": "0000",
  "account_number": "6729503010102",
  "bank": {
    "code": "0044",
    "acronym": "BSOL",
    "name": "Banco Sol, S.A.",
    "iban_prefix": "AO060044",
    "swift": "SOLOAOLU",
    "source": {
      "entity": "Banco Nacional de Angola (BNA)",
      "reference": "Lista de instituições bancárias autorizadas e Aviso n.º 06/2015",
      "url": "https://www.bna.ao"
    }
  }
}
```

### Validar um número telefónico

```bash
curl "https://angola-open-data-api.onrender.com/v1/phones/validate?number=%2B244923456789"
```

```json
{
  "normalized_number": "+244923456789",
  "valid": true,
  "reason": null,
  "type": "mobile",
  "prefix": "92",
  "operator_or_province": "Unitel"
}
```

---

## O que não está incluído na `1.0.0`

- Taxas de câmbio (fora do âmbito até existir fonte oficial definida).
- Feriados anteriores a 2019, feriados locais e tolerâncias de ponto decretadas pontualmente.
- Comparação exaustiva dos nomes de municípios e comunas com os quadros da Lei n.º 14/24.

---

## Testes e qualidade

```bash
ruff check .
ruff format --check .
mypy
pytest
```

Por defeito, `pytest` corre sobre SQLite temporário. Para correr contra PostgreSQL:

```bash
TEST_DATABASE_URL="postgresql+psycopg://angola:angola@localhost:5433/angola" pytest
```

---

## Contribuir

Encontraste um dado errado ou queres propor uma melhoria? Consulta o [guia de contribuição](CONTRIBUTING.md) e indica sempre a lei e a página do Diário da República.

Histórico de alterações em [CHANGELOG.md](CHANGELOG.md). Notas e ideias para próximas versões em [ROADMAP.md](ROADMAP.md).
