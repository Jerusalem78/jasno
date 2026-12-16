from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base, created_at_type, intpk, updated_at_type
from core.enums import LessonProgressStatus
from courses.models import CourseOrm

if TYPE_CHECKING:
    from tasks.models import TaskOrm
    from words.models import LessonWordOrm


class LessonOrm(Base):

    __tablename__ = "lessons"

    id : Mapped[intpk]
    course_id : Mapped[int] = mapped_column(ForeignKey("courses.id"))
    title : Mapped[str]
    description : Mapped[str]
    position : Mapped[int]
    created_at : Mapped[created_at_type]
    updated_at : Mapped[updated_at_type]

    course: Mapped["CourseOrm"] = relationship(back_populates="lessons")
    tasks: Mapped[list["TaskOrm"]] = relationship(back_populates="lesson")
    word_links: Mapped[list["LessonWordOrm"]] = relationship(
        back_populates="lesson",
        passive_deletes=True,
        order_by="LessonWordOrm.position",
    )
    user_progress: Mapped[list["UserLessonProgressOrm"]] = relationship(
        back_populates="lesson",
        passive_deletes=True,
    )


class UserLessonProgressOrm(Base):
    __tablename__ = "user_lesson_progress"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        primary_key=True,
    )
    status: Mapped[LessonProgressStatus] = mapped_column(
        default=LessonProgressStatus.NOT_STARTED,
        server_default=LessonProgressStatus.NOT_STARTED.name,
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[created_at_type]
    updated_at: Mapped[updated_at_type]

    lesson: Mapped["LessonOrm"] = relationship(back_populates="user_progress")
