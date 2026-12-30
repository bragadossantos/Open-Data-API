# Angola Open Data API

API pública e gratuita com dados de referência de Angola: divisão político-administrativa, feriados e taxas de câmbio. Cada dado indica a fonte oficial.

> Em construção. Ainda não há versão publicada.

## Correr em local

Com o Docker instalado:

```bash
docker compose up --build
```

Cria as tabelas, carrega os dados e serve a API em <http://localhost:8000>. A documentação fica em
<http://localhost:8000/docs> e o estado do serviço em <http://localhost:8000/health>.

Rotas disponíveis:

- `GET /health`
- `GET /v1/provincias` e `GET /v1/provincias/{codigo}`
- `GET /v1/provincias/{codigo}/municipios`
- `GET /v1/municipios` e `GET /v1/municipios/{codigo}`
- `GET /v1/municipios/{codigo}/comunas`
- `GET /v1/comunas` e `GET /v1/comunas/{codigo}`
- `GET /v1/feriados` e `GET /v1/feriados/{ano}`

Se a porta 8000 ou a 5433 estiverem ocupadas, define `API_PORT` ou `DB_PORT`.
