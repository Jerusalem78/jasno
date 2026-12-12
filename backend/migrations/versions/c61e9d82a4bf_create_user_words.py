"""Create personal word progress table.

Revision ID: c61e9d82a4bf
Revises: b7c42e9186ad
Create Date: 2026-12-12
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "c61e9d82a4bf"
down_revision: Union[str, Sequence[str], None] = "b7c42e9186ad"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


word_learning_status = postgresql.ENUM(
    "UNKNOWN",
    "LEARNING",
    "REPETITION",
    "LEARNED",
    name="wordlearningstatus",
    create_type=False,
)


def upgrade() -> None:
    op.execute(
        """
        DO $$
        BEGIN
            CREATE TYPE wordlearningstatus AS ENUM (
                'UNKNOWN', 'LEARNING', 'REPETITION', 'LEARNED'
            );
        EXCEPTION
            WHEN duplicate_object THEN NULL;
        END;
        $$;
        """
    )
    op.create_table(
        "user_words",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("word_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            word_learning_status,
            server_default="UNKNOWN",
            nullable=False,
        ),
        sa.Column(
            "correct_streak",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["word_id"], ["words.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "word_id"),
    )


def downgrade() -> None:
    op.drop_table("user_words")
    word_learning_status.drop(op.get_bind(), checkfirst=True)
