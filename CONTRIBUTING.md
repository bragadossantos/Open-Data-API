# Como contribuir

## Corrigir um dado

Abre uma issue com o modelo **Dado errado** e indica:

- o número da lei (por exemplo, Lei n.º 8/25);
- a página do Diário da República;
- o valor atual e o valor que a lei publica.

Sem fonte oficial, o dado não é alterado.

## Branches

| Branch | Para quê | Sai de | Entra em |
| --- | --- | --- | --- |
| `main` | Versões publicadas, com tag | | |
| `develop` | Integração do trabalho | `main` | |
| `feat-…`, `fix-…`, `docs-…`, `data-…`, `chore-…` | Uma tarefa | `develop` | `develop` |
| `release-x.y.z` | Preparar uma versão | `develop` | `main` |
| `hotfix-…` | Correção urgente | `main` | `main` |

Nada é enviado diretamente para `main` ou `develop`: tudo passa por Pull Request com o CI a passar.

Os nomes das branches são em minúsculas, separados por hífenes (ex.: `feat-rotas-provincias`).

**Os Pull Requests vão para `develop`.** O GitHub propõe `main` por defeito, por isso muda a branch de destino.

## Commits

Seguimos [Conventional Commits](https://www.conventionalcommits.org/pt-br/): `feat:`, `fix:`, `docs:`, `data:`, `test:`, `chore:`, `ci:`.

## Versões

Seguimos [versionamento semântico](https://semver.org/lang/pt-BR/):

1. Criar `release-x.y.z` a partir de `develop` e atualizar o `CHANGELOG.md` e a versão.
2. Abrir o Pull Request para `main` e juntar.
3. Criar a tag `vx.y.z` em `main`.
4. Abrir um Pull Request de `main` para `develop`.

Depois de um `hotfix`, faz também os passos 3 e 4.

## Correr em local

Precisas de Python 3.12 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pre-commit install
```

Antes de abrir o Pull Request:

```bash
ruff check . && ruff format --check . && mypy && pytest
```
