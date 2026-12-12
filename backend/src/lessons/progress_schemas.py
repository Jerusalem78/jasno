from datetime import datetime

from pydantic import BaseModel, ConfigDict

from core.enums import LessonProgressStatus


class LessonProgressRead(BaseModel):
    lesson_id: int
    status: LessonProgressStatus
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
