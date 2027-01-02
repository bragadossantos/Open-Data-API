from collections.abc import Awaitable, Callable
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app import __version__
from app.db import get_session
from app.routers import (
    bancos,
    divisao,
    documentos,
    feriados,
    hospitais,
    legislacao,
    localidades,
    referencias,
    telefones,
    universidades,
    veiculos,
)

app = FastAPI(
    title="Angola Open Data API",
    description="Dados de referência de Angola, com a fonte oficial de cada um.",
    version=__version__,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "HEAD", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def cache_control_headers(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Adiciona Cache-Control às respostas GET de referência em /v1."""
    response = await call_next(request)
    if (
        request.method == "GET"
        and response.status_code == 200
        and request.url.path.startswith("/v1/")
        and "cache-control" not in response.headers
    ):
        response.headers["Cache-Control"] = "public, max-age=3600"
    return response


app.include_router(divisao.router)
app.include_router(feriados.router)
app.include_router(bancos.router)
app.include_router(telefones.router)
app.include_router(documentos.router)
app.include_router(legislacao.router)
app.include_router(referencias.router)
app.include_router(veiculos.router)
app.include_router(universidades.router)
app.include_router(hospitais.router)
app.include_router(localidades.router)


class HealthStatus(BaseModel):
    status: Literal["ok", "error"]
    database: Literal["ok", "unavailable"]
    version: str


@app.get("/")
def root() -> dict[str, object]:
    """Informações gerais e links rápidos da API."""
    return {
        "name": "Angola Open Data API",
        "version": __version__,
        "description": "Dados de referência de Angola, com a fonte oficial de cada um.",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
        "health": "/health",
        "repository": "https://github.com/bragadossantos/Open-Data-API",
        "endpoints": [
            "/v1/provinces",
            "/v1/municipalities",
            "/v1/communes",
            "/v1/holidays",
            "/v1/banks",
            "/v1/phones/prefixes",
            "/v1/documents/validate-bi",
            "/v1/documents/validate-nif",
            "/v1/documents/validate-passport",
            "/v1/legislation",
            "/v1/country",
            "/v1/airports",
            "/v1/vehicles/plate-codes",
            "/v1/universities",
            "/v1/hospitals",
            "/v1/localities",
        ],
    }


@app.get("/ping")
def ping() -> dict[str, str]:
    """Resposta leve sem aceder à base de dados (útil para keep-alive/uptime)."""
    return {"status": "ok"}


@app.get("/health", responses={503: {"model": HealthStatus}})
def health(response: Response, session: Annotated[Session, Depends(get_session)]) -> HealthStatus:
    """Estado do serviço e da ligação à base de dados."""
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthStatus(status="error", database="unavailable", version=__version__)
    return HealthStatus(status="ok", database="ok", version=__version__)
