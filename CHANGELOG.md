# Changelog

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/) e o projeto usa [versionamento semântico](https://semver.org/lang/pt-BR/).

## [Por publicar]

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
