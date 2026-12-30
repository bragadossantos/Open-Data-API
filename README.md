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
Por agora só existe `/health`; as rotas dos dados vêm a seguir.

Se a porta 8000 ou a 5433 estiverem ocupadas, define `API_PORT` ou `DB_PORT`.
