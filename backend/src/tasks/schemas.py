from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from core.enums import TaskType


class TaskBase(BaseModel):
    type: TaskType
    question: str = Field(min_length=1, max_length=500)
    content: dict[str, Any]
    position: int = Field(ge=1)


class TaskCreate(TaskBase):
    correct_answer: dict[str, Any]


class TaskUpdate(BaseModel):
    type: TaskType | None = None
    question: str | None = Field(default=None, min_length=1, max_length=500)
    content: dict[str, Any] | None = None
    correct_answer: dict[str, Any] | None = None
    position: int | None = Field(default=None, ge=1)


class TaskRead(TaskBase):
    id: int
    lesson_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskAdminRead(TaskRead):
    correct_answer: dict[str, Any]


class TaskAttemptCreate(BaseModel):
    user_answer: dict[str, Any]


class TaskAttemptRead(BaseModel):
    id: int
    task_id: int
    user_answer: dict[str, Any]
    is_correct: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
