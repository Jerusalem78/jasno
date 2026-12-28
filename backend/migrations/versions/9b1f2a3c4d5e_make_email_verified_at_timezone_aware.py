"""make email_verified_at timezone aware

Revision ID: 9b1f2a3c4d5e
Revises: 48cc2360e91b
Create Date: 2026-12-16 12:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "9b1f2a3c4d5e"
down_revision: str | Sequence[str] | None = "48cc2360e91b"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "users",
        "email_verified_at",
        existing_type=sa.DateTime(),
        type_=sa.DateTime(timezone=True),
        existing_nullable=True,
        postgresql_using="email_verified_at AT TIME ZONE 'UTC'",
    )


def downgrade() -> None:
    op.alter_column(
        "users",
        "email_verified_at",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        existing_nullable=True,
        postgresql_using="email_verified_at AT TIME ZONE 'UTC'",
    )
