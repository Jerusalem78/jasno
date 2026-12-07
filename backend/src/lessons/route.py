from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from authentication.security import get_current_user
from lessons.schemas import LessonCreate, LessonRead, LessonUpdate
from lessons.service import LessonService
from users.models import UserOrm


lesson_router = APIRouter(prefix="/lessons", tags=["lessons"])


def get_lesson_service(session: AsyncSession = Depends(get_db)) -> LessonService:
    return LessonService(session)


@lesson_router.get("", response_model=list[LessonRead])
async def get_lessons(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: LessonService = Depends(get_lesson_service),
) -> list[LessonRead]:
    return await service.get_lessons(offset=offset, limit=limit)


@lesson_router.get("/{lesson_id}", response_model=LessonRead)
async def get_lesson(
    lesson_id: int,
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.get_lesson(lesson_id)


@lesson_router.post("", response_model=LessonRead)
async def create_lesson(
    data: LessonCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.create_lesson(data, current_user.id)


@lesson_router.patch("/{lesson_id}", response_model=LessonRead)
async def update_lesson(
    lesson_id: int,
    data: LessonUpdate,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.update_lesson(lesson_id, data, current_user.id)


@lesson_router.delete("/{lesson_id}", response_model=LessonRead)
async def delete_lesson(
    lesson_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonService = Depends(get_lesson_service),
) -> LessonRead:
    return await service.delete_lesson(lesson_id, current_user.id)
