from datetime import datetime

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base, created_at_type, intpk, updated_at_type
from core.enums import LangEnum, UserRole


class UserOrm(Base):
    __tablename__ = "users"

    id: Mapped[intpk]
    email : Mapped[str] = mapped_column(unique=True)
    password_hash : Mapped[str]
    name : Mapped[str]
    role : Mapped[UserRole]
    native_language : Mapped[LangEnum] = mapped_column(default=LangEnum.RU)
    pfp : Mapped[str] = mapped_column(default='media/pfps/default.jpg')
    daily_goal_minutes : Mapped[int] = mapped_column(default=15)
    is_active : Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[created_at_type]
    updated_at: Mapped[updated_at_type]
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    def __str__(self) -> str:
        return str(self.id)

class UserCourseOrm(Base):
    __tablename__ = "user_courses"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True)
