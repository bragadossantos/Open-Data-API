FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /srv

COPY pyproject.toml README.md LICENSE ./
COPY app app
# Instalação editável: a aplicação lê os CSV de data/ a partir da pasta do código.
RUN pip install --no-cache-dir -e .

COPY alembic.ini ./
COPY migrations migrations
COPY data data

RUN useradd --no-create-home api
USER api

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && python -m app.seed && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
