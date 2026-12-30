from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Comuna, Municipio, Provincia
from app.schemas import ComunaOut, Fonte, MunicipioOut, Pagina, ProvinciaOut
from app.texto import normalizar

router = APIRouter(prefix="/v1", tags=["divisão político-administrativa"])

_DIPLOMA = "Lei n.º 8/25, de 16 de Setembro"
_DIARIO = "I Série, n.º 176"

SessaoDep = Annotated[Session, Depends(get_session)]
PesquisaDep = Annotated[
    str | None,
    Query(min_length=1, description="Pesquisa por nome (ignora maiúsculas e acentos)."),
]
LimiteDep = Annotated[int, Query(ge=1, le=500, description="Número máximo de resultados.")]
DeslocamentoDep = Annotated[int, Query(ge=0, description="Número de resultados a saltar.")]


def _fonte(pagina: int) -> Fonte:
    return Fonte(diploma=_DIPLOMA, diario_da_republica=_DIARIO, pagina=pagina)


def _provincia_out(provincia: Provincia, sede_nome: str) -> ProvinciaOut:
    return ProvinciaOut(
        codigo=provincia.codigo,
        numero=provincia.numero,
        nome=provincia.nome,
        sede_codigo=provincia.sede_codigo,
        sede=sede_nome,
        fonte=_fonte(provincia.pagina),
    )


def _municipio_out(municipio: Municipio) -> MunicipioOut:
    return MunicipioOut(
        codigo=municipio.codigo,
        provincia_codigo=municipio.provincia_codigo,
        nome=municipio.nome,
        fonte=_fonte(municipio.pagina),
    )


def _comuna_out(comuna: Comuna) -> ComunaOut:
    return ComunaOut(
        codigo=comuna.codigo,
        municipio_codigo=comuna.municipio_codigo,
        nome=comuna.nome,
        fonte=_fonte(comuna.pagina),
    )


@router.get("/provincias", response_model=list[ProvinciaOut])
def listar_provincias(session: SessaoDep, q: PesquisaDep = None) -> list[ProvinciaOut]:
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
    return [_provincia_out(provincia, sede_nome) for provincia, sede_nome in linhas]


@router.get("/provincias/{codigo}", response_model=ProvinciaOut)
def obter_provincia(codigo: str, session: SessaoDep) -> ProvinciaOut:
    """Devolve o detalhe de uma província pelo seu código oficial (ex.: `LUA`, `UGE`)."""
    linha = session.execute(
        select(Provincia, Municipio.nome)
        .join(Municipio, Municipio.codigo == Provincia.sede_codigo)
        .where(Provincia.codigo == codigo.upper())
    ).one_or_none()
    if linha is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Província '{codigo}' não encontrada.",
        )
    return _provincia_out(linha[0], linha[1])


@router.get("/provincias/{codigo}/municipios", response_model=list[MunicipioOut])
def listar_municipios_da_provincia(
    codigo: str,
    session: SessaoDep,
    q: PesquisaDep = None,
) -> list[MunicipioOut]:
    """Lista os municípios pertencentes a uma província."""
    codigo_norm = codigo.upper()
    if session.get(Provincia, codigo_norm) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Província '{codigo}' não encontrada.",
        )
    consulta = (
        select(Municipio)
        .where(Municipio.provincia_codigo == codigo_norm)
        .order_by(Municipio.codigo)
    )
    if q is not None:
        consulta = consulta.where(Municipio.nome_normalizado.contains(normalizar(q)))
    municipios = session.scalars(consulta).all()
    return [_municipio_out(m) for m in municipios]


@router.get("/municipios", response_model=Pagina[MunicipioOut])
def listar_municipios(
    session: SessaoDep,
    provincia: Annotated[str | None, Query(description="Código da província (ex.: `LUA`).")] = None,
    q: PesquisaDep = None,
    limite: LimiteDep = 50,
    deslocamento: DeslocamentoDep = 0,
) -> Pagina[MunicipioOut]:
    """Lista os municípios de Angola com filtro opcional por província e pesquisa por nome."""
    filtros = []
    if provincia is not None:
        filtros.append(Municipio.provincia_codigo == provincia.upper())
    if q is not None:
        filtros.append(Municipio.nome_normalizado.contains(normalizar(q)))

    total = session.scalar(select(func.count()).select_from(Municipio).where(*filtros)) or 0
    municipios = session.scalars(
        select(Municipio)
        .where(*filtros)
        .order_by(Municipio.codigo)
        .limit(limite)
        .offset(deslocamento)
    ).all()
    return Pagina(
        total=total,
        limite=limite,
        deslocamento=deslocamento,
        itens=[_municipio_out(m) for m in municipios],
    )


@router.get("/municipios/{codigo}", response_model=MunicipioOut)
def obter_municipio(codigo: str, session: SessaoDep) -> MunicipioOut:
    """Devolve o detalhe de um município pelo seu código oficial (ex.: `0102`)."""
    municipio = session.get(Municipio, codigo)
    if municipio is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Município '{codigo}' não encontrado.",
        )
    return _municipio_out(municipio)


@router.get("/municipios/{codigo}/comunas", response_model=list[ComunaOut])
def listar_comunas_do_municipio(
    codigo: str,
    session: SessaoDep,
    q: PesquisaDep = None,
) -> list[ComunaOut]:
    """Lista as comunas pertencentes a um município."""
    if session.get(Municipio, codigo) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Município '{codigo}' não encontrado.",
        )
    consulta = select(Comuna).where(Comuna.municipio_codigo == codigo).order_by(Comuna.codigo)
    if q is not None:
        consulta = consulta.where(Comuna.nome_normalizado.contains(normalizar(q)))
    comunas = session.scalars(consulta).all()
    return [_comuna_out(c) for c in comunas]


@router.get("/comunas", response_model=Pagina[ComunaOut])
def listar_comunas(
    session: SessaoDep,
    municipio: Annotated[
        str | None, Query(description="Código do município (ex.: `0102`).")
    ] = None,
    provincia: Annotated[str | None, Query(description="Código da província (ex.: `CDA`).")] = None,
    q: PesquisaDep = None,
    limite: LimiteDep = 50,
    deslocamento: DeslocamentoDep = 0,
) -> Pagina[ComunaOut]:
    """Lista as comunas de Angola com filtros opcionais e pesquisa por nome."""
    base = select(Comuna)
    contagem = select(func.count()).select_from(Comuna)
    if provincia is not None:
        base = base.join(Municipio, Municipio.codigo == Comuna.municipio_codigo).where(
            Municipio.provincia_codigo == provincia.upper()
        )
        contagem = contagem.join(Municipio, Municipio.codigo == Comuna.municipio_codigo).where(
            Municipio.provincia_codigo == provincia.upper()
        )
    if municipio is not None:
        base = base.where(Comuna.municipio_codigo == municipio)
        contagem = contagem.where(Comuna.municipio_codigo == municipio)
    if q is not None:
        termo = normalizar(q)
        base = base.where(Comuna.nome_normalizado.contains(termo))
        contagem = contagem.where(Comuna.nome_normalizado.contains(termo))

    total = session.scalar(contagem) or 0
    comunas = session.scalars(base.order_by(Comuna.codigo).limit(limite).offset(deslocamento)).all()
    return Pagina(
        total=total,
        limite=limite,
        deslocamento=deslocamento,
        itens=[_comuna_out(c) for c in comunas],
    )


@router.get("/comunas/{codigo}", response_model=ComunaOut)
def obter_comuna(codigo: str, session: SessaoDep) -> ComunaOut:
    """Devolve o detalhe de uma comuna pelo seu código oficial (ex.: `AOCDA010201`)."""
    comuna = session.get(Comuna, codigo.upper())
    if comuna is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comuna '{codigo}' não encontrada.",
        )
    return _comuna_out(comuna)
