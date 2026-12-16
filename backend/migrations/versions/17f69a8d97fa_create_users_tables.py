"""create users tables

Revision ID: 17f69a8d97fa
Revises: c84a1479c8c4
Create Date: 2026-11-22 11:56:56.383065

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = '17f69a8d97fa'
down_revision: str | Sequence[str] | None = 'c84a1479c8c4'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
