"""add price update undo snapshots

Revision ID: b19ec4f57a02
Revises: a87e319b0d4f
"""
from alembic import op
import sqlalchemy as sa

revision = "b19ec4f57a02"
down_revision = "a87e319b0d4f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "actualizaciones_precios",
        sa.Column("detalles_guardados", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column("actualizaciones_precios", sa.Column("deshecha_en", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "actualizaciones_precios",
        sa.Column("deshecha_por_admin_id", sa.Integer(), sa.ForeignKey("admins.id", ondelete="RESTRICT"), nullable=True),
    )
    op.create_table(
        "detalles_actualizaciones_precios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("actualizacion_id", sa.Integer(), sa.ForeignKey("actualizaciones_precios.id", ondelete="CASCADE"), nullable=False),
        sa.Column("producto_id", sa.Integer(), sa.ForeignKey("productos.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("precio_anterior", sa.Numeric(14, 2), nullable=False),
        sa.UniqueConstraint("actualizacion_id", "producto_id"),
    )
    op.create_index("ix_detalles_actualizaciones_precios_actualizacion_id", "detalles_actualizaciones_precios", ["actualizacion_id"])
    op.create_index("ix_detalles_actualizaciones_precios_producto_id", "detalles_actualizaciones_precios", ["producto_id"])


def downgrade() -> None:
    op.drop_index("ix_detalles_actualizaciones_precios_producto_id", table_name="detalles_actualizaciones_precios")
    op.drop_index("ix_detalles_actualizaciones_precios_actualizacion_id", table_name="detalles_actualizaciones_precios")
    op.drop_table("detalles_actualizaciones_precios")
    op.drop_column("actualizaciones_precios", "deshecha_por_admin_id")
    op.drop_column("actualizaciones_precios", "deshecha_en")
    op.drop_column("actualizaciones_precios", "detalles_guardados")
