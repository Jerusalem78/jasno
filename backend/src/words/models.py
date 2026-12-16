from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base, created_at_type, intpk, updated_at_type
from core.enums import PartOfSpeechEnum, WordLearningStatus

if TYPE_CHECKING:
    from lessons.models import LessonOrm


class WordOrm(Base):
    __tablename__ = "words"

    id: Mapped[intpk]
    word: Mapped[str]                 
    translation: Mapped[str]          
    transcription: Mapped[str | None] 
    part_of_speech: Mapped[PartOfSpeechEnum | None]
    example: Mapped[str | None]       
    example_translation: Mapped[str | None]
    created_at: Mapped[created_at_type]
    updated_at: Mapped[updated_at_type]

    user_progress: Mapped[list["UserWordOrm"]] = relationship(
        back_populates="word",
        passive_deletes=True,
    )
    lesson_links: Mapped[list["LessonWordOrm"]] = relationship(
        back_populates="word",
        passive_deletes=True,
    )


class UserWordOrm(Base):
    __tablename__ = "user_words"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    word_id: Mapped[int] = mapped_column(
        ForeignKey("words.id", ondelete="CASCADE"),
        primary_key=True,
    )
    status: Mapped[WordLearningStatus] = mapped_column(
        default=WordLearningStatus.UNKNOWN,
        server_default=WordLearningStatus.UNKNOWN.name,
    )
    correct_streak: Mapped[int] = mapped_column(default=0, server_default="0")
    review_count: Mapped[int] = mapped_column(default=0, server_default="0")
    last_reviewed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[created_at_type]
    updated_at: Mapped[updated_at_type]

    word: Mapped["WordOrm"] = relationship(back_populates="user_progress")


class LessonWordOrm(Base):
    __tablename__ = "lesson_words"

    lesson_id: Mapped[int] = mapped_column(
        ForeignKey("lessons.id", ondelete="CASCADE"),
        primary_key=True,
    )
    word_id: Mapped[int] = mapped_column(
        ForeignKey("words.id", ondelete="CASCADE"),
        primary_key=True,
    )
    position: Mapped[int]

    lesson: Mapped["LessonOrm"] = relationship(back_populates="word_links")
    word: Mapped["WordOrm"] = relationship(back_populates="lesson_links")
