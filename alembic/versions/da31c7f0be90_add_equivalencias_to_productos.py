"""add equivalencias to productos

Revision ID: da31c7f0be90
Revises: b19ec4f57a02
"""
from alembic import op
import sqlalchemy as sa


revision = "da31c7f0be90"
down_revision = "b19ec4f57a02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("productos", sa.Column("equivalencias", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("productos", "equivalencias")
