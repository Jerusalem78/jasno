from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from lessons.schemas import LessonCreate, LessonRead, LessonUpdate
from lessons.service import LessonService


lesson_router = APIRouter(prefix="/lessons", tags=["lessons"])


def get_lesson_service(session: AsyncSession = Depends(get_db)) -> LessonService:
    return LessonService(session)


@lesson_router.get("", response_model=list[LessonRead])
async def get_lessons(
    service: LessonService = Depends(get_lesson_service),
) -> list[LessonRead]:
    return await service.get_lessons()


@lesson_router.get("/{lesson_id}", response_model=LessonRead)
async def get_lesson(
    lesson_id: int,
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.get_lesson(lesson_id)


@lesson_router.post("", response_model=LessonRead)
async def create_lesson(
    data: LessonCreate,
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.create_lesson(data)


@lesson_router.patch("/{lesson_id}", response_model=LessonRead)
async def update_lesson(
    lesson_id: int,
    data: LessonUpdate,
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.update_lesson(lesson_id, data)


@lesson_router.delete("/{lesson_id}", response_model=LessonRead)
async def delete_lesson(
    lesson_id: int,
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.delete_lesson(lesson_id)
