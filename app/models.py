from sqlalchemy import ForeignKey, MetaData, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


class Provincia(Base):
    __tablename__ = "provincia"

    codigo: Mapped[str] = mapped_column(String(3), primary_key=True)
    numero: Mapped[str] = mapped_column(String(2), unique=True)
    nome: Mapped[str] = mapped_column(String(100))
    nome_normalizado: Mapped[str] = mapped_column(String(100), index=True)
    sede_codigo: Mapped[str] = mapped_column(String(4))
    pagina: Mapped[int]


class Municipio(Base):
    __tablename__ = "municipio"

    codigo: Mapped[str] = mapped_column(String(4), primary_key=True)
    provincia_codigo: Mapped[str] = mapped_column(ForeignKey("provincia.codigo"), index=True)
    nome: Mapped[str] = mapped_column(String(100))
    nome_normalizado: Mapped[str] = mapped_column(String(100), index=True)
    pagina: Mapped[int]


class Comuna(Base):
    __tablename__ = "comuna"

    codigo: Mapped[str] = mapped_column(String(11), primary_key=True)
    municipio_codigo: Mapped[str] = mapped_column(ForeignKey("municipio.codigo"), index=True)
    nome: Mapped[str] = mapped_column(String(100))
    nome_normalizado: Mapped[str] = mapped_column(String(100), index=True)
    pagina: Mapped[int]
