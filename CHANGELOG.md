# Changelog

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/) e o projeto usa [versionamento semântico](https://semver.org/lang/pt-BR/).

## [Por publicar]

## [0.1.0] - 2026-12-30

### Adicionado

- Rotas `/v1/feriados` e `/v1/feriados/{ano}` com filtro por tipo (`feriado`, `ponte`, `celebracao`), dia da semana e fonte oficial (Lei n.º 11/18).
- Rotas `/v1` para a divisão político-administrativa: províncias, municípios e comunas com pesquisa normalizada, paginação e fonte oficial.
- Base da API com FastAPI, PostgreSQL, migrações Alembic, script `seed`, `/health` e Docker Compose.
- Estrutura do repositório: licença, guia de contribuição, modelos de issue e de Pull Request, e CI.
- Regras dos feriados, pontes e datas de celebração nacional (Lei n.º 11/18), a partir de 2019.
- Dados da divisão político-administrativa: 21 províncias, 326 municípios e 378 comunas.
