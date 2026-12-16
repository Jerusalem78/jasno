from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from core.enums import PartOfSpeechEnum, WordLearningStatus


class WordCreate(BaseModel):
    word: str = Field(min_length=1, max_length=200)
    translation: str = Field(min_length=1, max_length=500)
    transcription: str | None = Field(default=None, max_length=200)
    part_of_speech: PartOfSpeechEnum | None = None
    example: str | None = None
    example_translation: str | None = None


class WordUpdate(BaseModel):
    word: str | None = Field(default=None, min_length=1, max_length=200)
    translation: str | None = Field(default=None, min_length=1, max_length=500)
    transcription: str | None = Field(default=None, max_length=200)
    part_of_speech: PartOfSpeechEnum | None = None
    example: str | None = None
    example_translation: str | None = None


class WordRead(WordCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WordAnswerCreate(BaseModel):
    is_correct: bool


class UserWordRead(BaseModel):
    word: WordRead
    status: WordLearningStatus
    correct_streak: int
    review_count: int
    last_reviewed_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class LessonWordCreate(BaseModel):
    word_id: int = Field(gt=0)
    position: int = Field(ge=1)


class LessonWordRead(BaseModel):
    word: WordRead
    position: int

    model_config = ConfigDict(from_attributes=True)
