from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from core.database import Base, intpk, created_at_type, updated_at_type
from courses.models import CourseOrm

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
