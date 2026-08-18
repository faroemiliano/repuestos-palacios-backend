"""add precio to productos

Revision ID: f29c8d1e4a73
Revises: e14a6b7c8d90
"""
from alembic import op
import sqlalchemy as sa

revision = "f29c8d1e4a73"
down_revision = "e14a6b7c8d90"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("productos", sa.Column("precio", sa.Numeric(14, 2), nullable=True))


def downgrade() -> None:
    op.drop_column("productos", "precio")
