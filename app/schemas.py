from pydantic import BaseModel, ConfigDict


class Source(BaseModel):
    act: str
    official_gazette: str
    page: int


class Page[T](BaseModel):
    total: int
    limit: int
    offset: int
    items: list[T]


class ProvinceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    number: str
    name: str
    headquarters_code: str
    headquarters: str
    source: Source


class MunicipalityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    province_code: str
    name: str
    source: Source


class CommuneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    municipality_code: str
    name: str
    source: Source
