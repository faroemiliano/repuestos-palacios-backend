"""add linea to productos

Revision ID: e14a6b7c8d90
Revises: c36ab0e89a8f
"""
from alembic import op
import sqlalchemy as sa

revision = "e14a6b7c8d90"
down_revision = "c36ab0e89a8f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("productos", sa.Column("linea_id", sa.Integer(), nullable=True))
    op.create_index(op.f("ix_productos_linea_id"), "productos", ["linea_id"])
    op.create_foreign_key(
        "fk_productos_linea_id_categorias",
        "productos",
        "categorias",
        ["linea_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.drop_constraint("fk_productos_linea_id_categorias", "productos", type_="foreignkey")
    op.drop_index(op.f("ix_productos_linea_id"), table_name="productos")
    op.drop_column("productos", "linea_id")
