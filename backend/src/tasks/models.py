from sqlalchemy import ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base, intpk, created_at_type, updated_at_type
from core.enums import TaskType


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
