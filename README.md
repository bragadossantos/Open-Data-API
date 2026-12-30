# Angola Open Data API

API pública e gratuita com dados de referência de Angola — **divisão político-administrativa**, **feriados nacionais**, **bancos/IBAN** e **prefixos telefónicos** — onde cada dado indica a fonte oficial.

- **API pública:** <https://angola-open-data-api.onrender.com>
- **Versão actual:** `0.2.0`
- **Documentação interactiva (Swagger UI):** <https://angola-open-data-api.onrender.com/docs>
- **Especificação OpenAPI:** <https://angola-open-data-api.onrender.com/openapi.json>
- **ReDoc:** <https://angola-open-data-api.onrender.com/redoc>
- **Licença:** [MIT](LICENSE)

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
| `GET` | `/ping` | Resposta leve sem aceder à base de dados (útil para monitorização/keep-alive). |
| `GET` | `/health` | Estado da API e da ligação à base de dados (`200` ou `503`). |

### Divisão político-administrativa (`/v1`)

Todos os códigos de província e comuna aceitam maiúsculas ou minúsculas (ex.: `uge` ou `UGE`). A pesquisa `?q=` ignora maiúsculas e acentos (`uige` encontra `Uíge`).

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/provincias` | `q` | Lista as 21 províncias por ordem oficial. |
| `GET` | `/v1/provincias/{codigo}` | — | Detalhe da província, incluindo `sede` e `fonte`. |
| `GET` | `/v1/provincias/{codigo}/municipios` | `q` | Municípios pertencentes à província. |
| `GET` | `/v1/municipios` | `provincia`, `q`, `limite` (1–500, def. 50), `deslocamento` (def. 0) | Lista paginada de municípios. |
| `GET` | `/v1/municipios/{codigo}` | — | Detalhe de um município pelo código oficial (ex.: `0102`). |
| `GET` | `/v1/municipios/{codigo}/comunas` | `q` | Comunas pertencentes ao município. |
| `GET` | `/v1/comunas` | `municipio`, `provincia`, `q`, `limite` (1–500, def. 50), `deslocamento` (def. 0) | Lista paginada de comunas. |
| `GET` | `/v1/comunas/{codigo}` | — | Detalhe de uma comuna pelo código oficial (ex.: `AOCDA010201`). |

### Feriados (`/v1`)

Calculados a partir de `2019` com base na Lei n.º 11/18. Anos anteriores a `2019` devolvem `422`.

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/feriados` | `ano` (def. ano actual, ≥ 2019), `tipo` (`feriado`, `ponte`, `celebracao`) | Feriados, pontes e celebrações do ano. |
| `GET` | `/v1/feriados/{ano}` | `tipo` (`feriado`, `ponte`, `celebracao`) | Mesmo resultado, com o ano no caminho. |

### Bancos e IBAN (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/bancos` | `q` | Lista bancos comerciais licenciados pelo BNA (nome, sigla, código, prefixo IBAN e SWIFT). |
| `GET` | `/v1/bancos/validar-iban` | `iban` | Valida IBAN angolano (25 caracteres, ISO 7064 Mod 97-10) e identifica o banco. |
| `GET` | `/v1/bancos/{identificador}` | — | Detalhe de um banco pelo código BNA (ex.: `0040`) ou sigla (ex.: `BAI`). |

### Telefones (`/v1`)

| Método | Rota | Parâmetros de consulta | Descrição |
| --- | --- | --- | --- |
| `GET` | `/v1/telefones/prefixos` | `tipo` (`fixo`, `movel`), `q` | Lista prefixos do Plano Nacional de Numeração (INACOM). |
| `GET` | `/v1/telefones/validar` | `numero` | Valida e classifica um número angolano (`+244` + 9 dígitos E.164). |

---

## Exemplos de utilização

### Pesquisar uma província sem acentos

```bash
curl "http://localhost:8000/v1/provincias?q=uige"
```

```json
[
  {
    "codigo": "UGE",
    "numero": "03",
    "nome": "Uíge",
    "sede_codigo": "0314",
    "sede": "Uíge",
    "fonte": {
      "diploma": "Lei n.º 8/25, de 16 de Setembro",
      "diario_da_republica": "I Série, n.º 176",
      "pagina": 20316
    }
  }
]
```

### Listar municípios com paginação e filtro

```bash
curl "http://localhost:8000/v1/municipios?provincia=UGE&limite=2&deslocamento=0"
```

```json
{
  "total": 23,
  "limite": 2,
  "deslocamento": 0,
  "itens": [
    {
      "codigo": "0301",
      "provincia_codigo": "UGE",
      "nome": "Dange Quitexe",
      "fonte": {
        "diploma": "Lei n.º 8/25, de 16 de Setembro",
        "diario_da_republica": "I Série, n.º 176",
        "pagina": 20316
      }
    }
  ]
}
```

### Obter apenas as pontes de um ano

```bash
curl "http://localhost:8000/v1/feriados/2027?tipo=ponte"
```

```json
{
  "ano": 2027,
  "fonte": {
    "diploma": "Lei n.º 11/18, de 28 de Setembro",
    "diario_da_republica": "I Série, n.º 147",
    "paginas": "4659-4660"
  },
  "dias": [
    {
      "data": "2027-02-05",
      "nome": "Dia do Início da Luta Armada de Libertação Nacional (ponte)",
      "tipo": "ponte",
      "dia_semana": "sexta-feira"
    }
  ]
}
```

### Validar um IBAN angolano

```bash
curl "https://angola-open-data-api.onrender.com/v1/bancos/validar-iban?iban=AO06004400006729503010102"
```

```json
{
  "iban": "AO06004400006729503010102",
  "valido": true,
  "motivo": null,
  "codigo_banco": "0044",
  "codigo_balcao": "0000",
  "numero_conta": "6729503010102",
  "banco": {
    "codigo": "0044",
    "sigla": "BSOL",
    "nome": "Banco Sol, S.A.",
    "prefixo_iban": "AO060044",
    "swift": "SOLOAOLU",
    "fonte": {
      "entidade": "Banco Nacional de Angola (BNA)",
      "referencia": "Lista de instituições bancárias autorizadas e Aviso n.º 06/2015",
      "url": "https://www.bna.ao"
    }
  }
}
```

### Validar um número telefónico

```bash
curl "https://angola-open-data-api.onrender.com/v1/telefones/validar?numero=%2B244923456789"
```

```json
{
  "numero_normalizado": "+244923456789",
  "valido": true,
  "motivo": null,
  "tipo": "movel",
  "prefixo": "92",
  "operadora_ou_provincia": "Unitel"
}
```

---

## O que não está incluído na `0.2.0`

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

Histórico de alterações em [CHANGELOG.md](CHANGELOG.md).
