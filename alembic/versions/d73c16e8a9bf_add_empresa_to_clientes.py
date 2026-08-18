"""add empresa to clientes

Revision ID: d73c16e8a9bf
Revises: b40fa243be1a
"""
from alembic import op
import sqlalchemy as sa

revision = "d73c16e8a9bf"
down_revision = "b40fa243be1a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("clientes", sa.Column("empresa", sa.String(length=150), nullable=True))


def downgrade() -> None:
    op.drop_column("clientes", "empresa")
