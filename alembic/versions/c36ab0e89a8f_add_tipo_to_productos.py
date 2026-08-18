"""add tipo to productos

Revision ID: c36ab0e89a8f
Revises: a32f5676e229
Create Date: 2026-08-16 19:29:51.574914

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c36ab0e89a8f'
down_revision: Union[str, Sequence[str], None] = 'a32f5676e229'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        "productos",
        sa.Column(
            "tipo_id",
            sa.Integer(),
            nullable=True,
        ),
    )

    op.create_index(
        op.f("ix_productos_tipo_id"),
        "productos",
        ["tipo_id"],
        unique=False,
    )

    op.create_foreign_key(
        "fk_productos_tipo_id_categorias",
        "productos",
        "categorias",
        ["tipo_id"],
        ["id"],
        ondelete="RESTRICT",
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        "fk_productos_tipo_id_categorias",
        "productos",
        type_="foreignkey",
    )

    op.drop_index(
        op.f("ix_productos_tipo_id"),
        table_name="productos",
    )

    op.drop_column(
        "productos",
        "tipo_id",
    )
