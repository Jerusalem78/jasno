"""Add total review count to saved words.

Revision ID: 48cc2360e91b
Revises: f3c8b29d41a7
Create Date: 2026-12-16
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "48cc2360e91b"
down_revision: str | Sequence[str] | None = "f3c8b29d41a7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "user_words",
        sa.Column("review_count", sa.Integer(), server_default="0", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("user_words", "review_count")
