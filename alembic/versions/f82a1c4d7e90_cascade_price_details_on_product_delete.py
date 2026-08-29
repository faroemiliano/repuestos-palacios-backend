"""cascade price details on product delete

Revision ID: f82a1c4d7e90
Revises: da31c7f0be90
"""

from alembic import op


revision = "f82a1c4d7e90"
down_revision = "da31c7f0be90"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint(
        "detalles_actualizaciones_precios_producto_id_fkey",
        "detalles_actualizaciones_precios",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "detalles_actualizaciones_precios_producto_id_fkey",
        "detalles_actualizaciones_precios",
        "productos",
        ["producto_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(
        "detalles_actualizaciones_precios_producto_id_fkey",
        "detalles_actualizaciones_precios",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "detalles_actualizaciones_precios_producto_id_fkey",
        "detalles_actualizaciones_precios",
        "productos",
        ["producto_id"],
        ["id"],
        ondelete="RESTRICT",
    )
