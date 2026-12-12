from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from authentication.security import get_current_user
from lessons.schemas import LessonCreate, LessonRead, LessonUpdate
from lessons.service import LessonService
from lessons.progress_service import LessonProgressService
from lessons.progress_schemas import LessonProgressRead
from users.models import UserOrm
from words.lesson_service import LessonWordService
from words.schemas import LessonWordCreate, LessonWordRead


lesson_router = APIRouter(prefix="/lessons", tags=["lessons"])


def get_lesson_service(session: AsyncSession = Depends(get_db)) -> LessonService:
    return LessonService(session)


def get_lesson_word_service(
    session: AsyncSession = Depends(get_db),
) -> LessonWordService:
    return LessonWordService(session)


def get_lesson_progress_service(
    session: AsyncSession = Depends(get_db),
) -> LessonProgressService:
    return LessonProgressService(session)


@lesson_router.get("/progress/me", response_model=list[LessonProgressRead])
async def get_my_lesson_progress(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: UserOrm = Depends(get_current_user),
    service: LessonProgressService = Depends(get_lesson_progress_service),
) -> list[LessonProgressRead]:
    return await service.get_my_progress(current_user.id, offset, limit)


@lesson_router.get("/{lesson_id}/progress", response_model=LessonProgressRead)
async def get_lesson_progress(
    lesson_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonProgressService = Depends(get_lesson_progress_service),
) -> LessonProgressRead:
    return await service.get_lesson_progress(current_user.id, lesson_id)


@lesson_router.post("/{lesson_id}/progress/start", response_model=LessonProgressRead)
async def start_lesson(
    lesson_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonProgressService = Depends(get_lesson_progress_service),
) -> LessonProgressRead:
    return await service.start_lesson(current_user.id, lesson_id)


@lesson_router.post("/{lesson_id}/progress/complete", response_model=LessonProgressRead)
async def complete_lesson(
    lesson_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonProgressService = Depends(get_lesson_progress_service),
) -> LessonProgressRead:
    return await service.complete_lesson(current_user.id, lesson_id)


@lesson_router.get("/{lesson_id}/words", response_model=list[LessonWordRead])
async def get_lesson_words(
    lesson_id: int,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: LessonWordService = Depends(get_lesson_word_service),
) -> list[LessonWordRead]:
    return await service.get_lesson_words(lesson_id, offset, limit)


@lesson_router.post("/{lesson_id}/words", response_model=LessonWordRead)
async def add_word_to_lesson(
    lesson_id: int,
    data: LessonWordCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonWordService = Depends(get_lesson_word_service),
) -> LessonWordRead:
    return await service.add_word_to_lesson(lesson_id, data, current_user.id)


@lesson_router.delete("/{lesson_id}/words/{word_id}", status_code=204)
async def remove_word_from_lesson(
    lesson_id: int,
    word_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: LessonWordService = Depends(get_lesson_word_service),
) -> None:
    await service.remove_word_from_lesson(lesson_id, word_id, current_user.id)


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
