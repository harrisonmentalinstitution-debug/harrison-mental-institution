"""Initial schema — creates all tables from the SQLAlchemy metadata.

This baseline migration builds the full schema directly from the ORM metadata,
guaranteeing it always matches the models. Subsequent migrations should use
`alembic revision --autogenerate` for incremental changes.

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-09
"""
from __future__ import annotations

from alembic import op

from app.models import Base

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
