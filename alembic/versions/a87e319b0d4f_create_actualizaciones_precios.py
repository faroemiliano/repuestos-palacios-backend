"""create actualizaciones precios

Revision ID: a87e319b0d4f
Revises: e61db724cf32
"""
from alembic import op
import sqlalchemy as sa

revision = "a87e319b0d4f"
down_revision = "e61db724cf32"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "actualizaciones_precios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("porcentaje", sa.Numeric(8, 2), nullable=False),
        sa.Column("solo_activos", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("productos_actualizados", sa.Integer(), nullable=False),
        sa.Column("admin_id", sa.Integer(), sa.ForeignKey("admins.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("actualizaciones_precios")
