"""create clientes table

Revision ID: b40fa243be1a
Revises: f29c8d1e4a73
"""
from alembic import op
import sqlalchemy as sa

revision = "b40fa243be1a"
down_revision = "f29c8d1e4a73"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "clientes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("google_id", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("nombre", sa.String(length=150), nullable=True),
        sa.Column("telefono", sa.String(length=50), nullable=True),
        sa.Column("foto", sa.String(length=500), nullable=True),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("google_id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_clientes_google_id", "clientes", ["google_id"])
    op.create_index("ix_clientes_email", "clientes", ["email"])


def downgrade() -> None:
    op.drop_index("ix_clientes_email", table_name="clientes")
    op.drop_index("ix_clientes_google_id", table_name="clientes")
    op.drop_table("clientes")
