from pydantic import BaseModel, ConfigDict


class Fonte(BaseModel):
    diploma: str
    diario_da_republica: str
    pagina: int


class Pagina[T](BaseModel):
    total: int
    limite: int
    deslocamento: int
    itens: list[T]


class ProvinciaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    numero: str
    nome: str
    sede_codigo: str
    sede: str
    fonte: Fonte


class MunicipioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    provincia_codigo: str
    nome: str
    fonte: Fonte


class ComunaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    municipio_codigo: str
    nome: str
    fonte: Fonte
