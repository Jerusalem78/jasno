"""Create lesson to word links.

Revision ID: d84a21c6f930
Revises: c61e9d82a4bf
Create Date: 2026-12-12
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d84a21c6f930"
down_revision: str | Sequence[str] | None = "c61e9d82a4bf"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "lesson_words",
        sa.Column("lesson_id", sa.Integer(), nullable=False),
        sa.Column("word_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["lesson_id"], ["lessons.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["word_id"], ["words.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("lesson_id", "word_id"),
    )


def downgrade() -> None:
    op.drop_table("lesson_words")
