"""Create user task attempts table.

Revision ID: f3c8b29d41a7
Revises: e25c4a91d837
Create Date: 2026-12-12
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f3c8b29d41a7"
down_revision: Union[str, Sequence[str], None] = "e25c4a91d837"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_task_attempts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("task_id", sa.Integer(), nullable=False),
        sa.Column("user_answer", sa.JSON(), nullable=False),
        sa.Column("is_correct", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["task_id"], ["tasks.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_user_task_attempts_user_task_created",
        "user_task_attempts",
        ["user_id", "task_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_user_task_attempts_user_task_created",
        table_name="user_task_attempts",
    )
    op.drop_table("user_task_attempts")
