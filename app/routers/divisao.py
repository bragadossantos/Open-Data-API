from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Comuna, Municipio, Provincia
from app.schemas import CommuneOut, MunicipalityOut, Page, ProvinceOut, Source
from app.texto import normalizar

router = APIRouter(prefix="/v1", tags=["administrative division"])

_DIPLOMA = "Lei n.º 8/25, de 16 de Setembro"
_DIARIO = "I Série, n.º 176"

SessaoDep = Annotated[Session, Depends(get_session)]
SearchDep = Annotated[
    str | None,
    Query(min_length=1, description="Pesquisa por nome (ignora maiúsculas e acentos)."),
]
LimitDep = Annotated[int, Query(ge=1, le=500, description="Número máximo de resultados.")]
OffsetDep = Annotated[int, Query(ge=0, description="Número de resultados a saltar.")]


def _source(pagina: int) -> Source:
    return Source(act=_DIPLOMA, official_gazette=_DIARIO, page=pagina)


def _province_out(provincia: Provincia, sede_nome: str) -> ProvinceOut:
    return ProvinceOut(
        code=provincia.codigo,
        number=provincia.numero,
        name=provincia.nome,
        headquarters_code=provincia.sede_codigo,
        headquarters=sede_nome,
        source=_source(provincia.pagina),
    )


def _municipality_out(municipio: Municipio) -> MunicipalityOut:
    return MunicipalityOut(
        code=municipio.codigo,
        province_code=municipio.provincia_codigo,
        name=municipio.nome,
        source=_source(municipio.pagina),
    )


def _commune_out(comuna: Comuna) -> CommuneOut:
    return CommuneOut(
        code=comuna.codigo,
        municipality_code=comuna.municipio_codigo,
        name=comuna.nome,
        source=_source(comuna.pagina),
    )


@router.get("/provinces", response_model=list[ProvinceOut])
def list_provinces(session: SessaoDep, q: SearchDep = None) -> list[ProvinceOut]:
    """Lista as províncias de Angola, ordenadas pelo número oficial."""
    consulta = (
        select(Provincia, Municipio.nome)
        .join(Municipio, Municipio.codigo == Provincia.sede_codigo)
        .order_by(Provincia.numero)
    )
    if q is not None:
        termo = normalizar(q)
        consulta = consulta.where(Provincia.nome_normalizado.contains(termo))
    linhas = session.execute(consulta).all()
    return [_province_out(provincia, sede_nome) for provincia, sede_nome in linhas]


@router.get("/provinces/{code}", response_model=ProvinceOut)
def get_province(code: str, session: SessaoDep) -> ProvinceOut:
    """Devolve o detalhe de uma província pelo seu código oficial (ex.: `LUA`, `UGE`)."""
    linha = session.execute(
        select(Provincia, Municipio.nome)
        .join(Municipio, Municipio.codigo == Provincia.sede_codigo)
        .where(Provincia.codigo == code.upper())
    ).one_or_none()
    if linha is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Província '{code}' não encontrada.",
        )
    return _province_out(linha[0], linha[1])


@router.get("/provinces/{code}/municipalities", response_model=list[MunicipalityOut])
def list_province_municipalities(
    code: str,
    session: SessaoDep,
    q: SearchDep = None,
) -> list[MunicipalityOut]:
    """Lista os municípios pertencentes a uma província."""
    codigo_norm = code.upper()
    if session.get(Provincia, codigo_norm) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Província '{code}' não encontrada.",
        )
    consulta = (
        select(Municipio)
        .where(Municipio.provincia_codigo == codigo_norm)
        .order_by(Municipio.codigo)
    )
    if q is not None:
        consulta = consulta.where(Municipio.nome_normalizado.contains(normalizar(q)))
    municipios = session.scalars(consulta).all()
    return [_municipality_out(m) for m in municipios]


@router.get("/municipalities", response_model=Page[MunicipalityOut])
def list_municipalities(
    session: SessaoDep,
    province: Annotated[str | None, Query(description="Código da província (ex.: `LUA`).")] = None,
    q: SearchDep = None,
    limit: LimitDep = 50,
    offset: OffsetDep = 0,
) -> Page[MunicipalityOut]:
    """Lista os municípios de Angola com filtro opcional por província e pesquisa por nome."""
    filtros = []
    if province is not None:
        filtros.append(Municipio.provincia_codigo == province.upper())
    if q is not None:
        filtros.append(Municipio.nome_normalizado.contains(normalizar(q)))

    total = session.scalar(select(func.count()).select_from(Municipio).where(*filtros)) or 0
    municipios = session.scalars(
        select(Municipio).where(*filtros).order_by(Municipio.codigo).limit(limit).offset(offset)
    ).all()
    return Page(
        total=total,
        limit=limit,
        offset=offset,
        items=[_municipality_out(m) for m in municipios],
    )


@router.get("/municipalities/{code}", response_model=MunicipalityOut)
def get_municipality(code: str, session: SessaoDep) -> MunicipalityOut:
    """Devolve o detalhe de um município pelo seu código oficial (ex.: `0102`)."""
    municipio = session.get(Municipio, code)
    if municipio is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Município '{code}' não encontrado.",
        )
    return _municipality_out(municipio)


@router.get("/municipalities/{code}/communes", response_model=list[CommuneOut])
def list_municipality_communes(
    code: str,
    session: SessaoDep,
    q: SearchDep = None,
) -> list[CommuneOut]:
    """Lista as comunas pertencentes a um município."""
    if session.get(Municipio, code) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Município '{code}' não encontrado.",
        )
    consulta = select(Comuna).where(Comuna.municipio_codigo == code).order_by(Comuna.codigo)
    if q is not None:
        consulta = consulta.where(Comuna.nome_normalizado.contains(normalizar(q)))
    comunas = session.scalars(consulta).all()
    return [_commune_out(c) for c in comunas]


@router.get("/communes", response_model=Page[CommuneOut])
def list_communes(
    session: SessaoDep,
    municipality: Annotated[
        str | None, Query(description="Código do município (ex.: `0102`).")
    ] = None,
    province: Annotated[str | None, Query(description="Código da província (ex.: `CDA`).")] = None,
    q: SearchDep = None,
    limit: LimitDep = 50,
    offset: OffsetDep = 0,
) -> Page[CommuneOut]:
    """Lista as comunas de Angola com filtros opcionais e pesquisa por nome."""
    base = select(Comuna)
    contagem = select(func.count()).select_from(Comuna)
    if province is not None:
        base = base.join(Municipio, Municipio.codigo == Comuna.municipio_codigo).where(
            Municipio.provincia_codigo == province.upper()
        )
        contagem = contagem.join(Municipio, Municipio.codigo == Comuna.municipio_codigo).where(
            Municipio.provincia_codigo == province.upper()
        )
    if municipality is not None:
        base = base.where(Comuna.municipio_codigo == municipality)
        contagem = contagem.where(Comuna.municipio_codigo == municipality)
    if q is not None:
        termo = normalizar(q)
        base = base.where(Comuna.nome_normalizado.contains(termo))
        contagem = contagem.where(Comuna.nome_normalizado.contains(termo))

    total = session.scalar(contagem) or 0
    comunas = session.scalars(base.order_by(Comuna.codigo).limit(limit).offset(offset)).all()
    return Page(
        total=total,
        limit=limit,
        offset=offset,
        items=[_commune_out(c) for c in comunas],
    )


@router.get("/communes/{code}", response_model=CommuneOut)
def get_commune(code: str, session: SessaoDep) -> CommuneOut:
    """Devolve o detalhe de uma comuna pelo seu código oficial (ex.: `AOCDA010201`)."""
    comuna = session.get(Comuna, code.upper())
    if comuna is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comuna '{code}' não encontrada.",
        )
    return _commune_out(comuna)
