from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base, created_at_type, intpk, updated_at_type
from core.enums import TaskType

if TYPE_CHECKING:
    from lessons.models import LessonOrm


class TaskOrm(Base):
    __tablename__ = "tasks"

    id: Mapped[intpk]
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    type: Mapped[TaskType]
    question: Mapped[str]
    content: Mapped[dict] = mapped_column(JSON)
    correct_answer: Mapped[dict] = mapped_column(JSON)
    position: Mapped[int]
    created_at: Mapped[created_at_type]
    updated_at: Mapped[updated_at_type]

    lesson: Mapped["LessonOrm"] = relationship(back_populates="tasks")
    attempts: Mapped[list["UserTaskAttemptOrm"]] = relationship(
        back_populates="task",
        passive_deletes=True,
    )


class UserTaskAttemptOrm(Base):
    __tablename__ = "user_task_attempts"
    __table_args__ = (
        Index(
            "ix_user_task_attempts_user_task_created",
            "user_id",
            "task_id",
            "created_at",
        ),
    )

    id: Mapped[intpk]
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"))
    user_answer: Mapped[dict] = mapped_column(JSON)
    is_correct: Mapped[bool]
    created_at: Mapped[created_at_type]

    task: Mapped["TaskOrm"] = relationship(back_populates="attempts")
