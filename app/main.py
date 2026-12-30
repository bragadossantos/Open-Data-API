from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app import __version__
from app.db import get_session
from app.routers import bancos, divisao, feriados, telefones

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
app.include_router(divisao.router)
app.include_router(feriados.router)
app.include_router(bancos.router)
app.include_router(telefones.router)


class Saude(BaseModel):
    estado: Literal["ok", "erro"]
    base_de_dados: Literal["ok", "indisponivel"]
    versao: str


@app.get("/ping")
def ping() -> dict[str, str]:
    """Resposta leve sem aceder à base de dados (útil para keep-alive/uptime)."""
    return {"estado": "ok"}


@app.get("/health", responses={503: {"model": Saude}})
def health(response: Response, session: Annotated[Session, Depends(get_session)]) -> Saude:
    """Estado do serviço e da ligação à base de dados."""
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return Saude(estado="erro", base_de_dados="indisponivel", versao=__version__)
    return Saude(estado="ok", base_de_dados="ok", versao=__version__)
