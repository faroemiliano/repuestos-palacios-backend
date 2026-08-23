"""add estado to clientes

Revision ID: e61db724cf32
Revises: d73c16e8a9bf
"""
from alembic import op
import sqlalchemy as sa

revision = "e61db724cf32"
down_revision = "d73c16e8a9bf"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "clientes",
        sa.Column("estado", sa.String(length=20), nullable=True, server_default="pendiente"),
    )
    # Los registros previos ya pertenecían a clientes creados antes del flujo
    # de aprobación; se conservan habilitados.
    op.execute("UPDATE clientes SET estado = 'aprobado' WHERE estado IS NULL OR estado = 'pendiente'")
    op.alter_column("clientes", "estado", nullable=False, server_default="pendiente")


def downgrade() -> None:
    op.drop_column("clientes", "estado")
