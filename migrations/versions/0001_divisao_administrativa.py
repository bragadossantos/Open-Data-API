"""Tabelas da divisão político-administrativa

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "provincia",
        sa.Column("codigo", sa.String(3), nullable=False),
        sa.Column("numero", sa.String(2), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("nome_normalizado", sa.String(100), nullable=False),
        sa.Column("sede_codigo", sa.String(4), nullable=False),
        sa.Column("pagina", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("codigo", name="pk_provincia"),
        sa.UniqueConstraint("numero", name="uq_provincia_numero"),
    )
    op.create_index("ix_provincia_nome_normalizado", "provincia", ["nome_normalizado"])
    op.create_table(
        "municipio",
        sa.Column("codigo", sa.String(4), nullable=False),
        sa.Column("provincia_codigo", sa.String(3), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("nome_normalizado", sa.String(100), nullable=False),
        sa.Column("pagina", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["provincia_codigo"],
            ["provincia.codigo"],
            name="fk_municipio_provincia_codigo_provincia",
        ),
        sa.PrimaryKeyConstraint("codigo", name="pk_municipio"),
    )
    op.create_index("ix_municipio_nome_normalizado", "municipio", ["nome_normalizado"])
    op.create_index("ix_municipio_provincia_codigo", "municipio", ["provincia_codigo"])
    op.create_table(
        "comuna",
        sa.Column("codigo", sa.String(11), nullable=False),
        sa.Column("municipio_codigo", sa.String(4), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("nome_normalizado", sa.String(100), nullable=False),
        sa.Column("pagina", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["municipio_codigo"],
            ["municipio.codigo"],
            name="fk_comuna_municipio_codigo_municipio",
        ),
        sa.PrimaryKeyConstraint("codigo", name="pk_comuna"),
    )
    op.create_index("ix_comuna_municipio_codigo", "comuna", ["municipio_codigo"])
    op.create_index("ix_comuna_nome_normalizado", "comuna", ["nome_normalizado"])


def downgrade() -> None:
    op.drop_table("comuna")
    op.drop_table("municipio")
    op.drop_table("provincia")
