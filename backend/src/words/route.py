from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.security import get_current_user
from core.database import get_db
from core.enums import WordLearningStatus
from users.models import UserOrm
from words.schemas import (
    UserWordRead,
    WordAnswerCreate,
    WordCreate,
    WordRead,
    WordUpdate,
)
from words.service import WordService
from words.user_service import UserWordService

word_router = APIRouter(prefix="/words", tags=["words"])


def get_word_service(session: AsyncSession = Depends(get_db)) -> WordService:
    return WordService(session)


def get_user_word_service(session: AsyncSession = Depends(get_db)) -> UserWordService:
    return UserWordService(session)


@word_router.get("/me", response_model=list[UserWordRead])
async def get_my_words(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    status: WordLearningStatus | None = None,
    current_user: UserOrm = Depends(get_current_user),
    service: UserWordService = Depends(get_user_word_service),
) -> list[UserWordRead]:
    return await service.get_my_words(
        user_id=current_user.id,
        offset=offset,
        limit=limit,
        status=status,
    )


@word_router.post("/{word_id}/save", response_model=UserWordRead)
async def save_word(
    word_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: UserWordService = Depends(get_user_word_service),
) -> UserWordRead:
    return await service.save_word(current_user.id, word_id)


@word_router.delete("/{word_id}/save", status_code=204)
async def remove_word(
    word_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: UserWordService = Depends(get_user_word_service),
) -> None:
    await service.remove_word(current_user.id, word_id)


@word_router.post("/{word_id}/answer", response_model=UserWordRead)
async def answer_word(
    word_id: int,
    data: WordAnswerCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: UserWordService = Depends(get_user_word_service),
) -> UserWordRead:
    return await service.answer_word(current_user.id, word_id, data)


@word_router.get("", response_model=list[WordRead])
async def get_words(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: WordService = Depends(get_word_service),
) -> list[WordRead]:
    return await service.get_words(offset=offset, limit=limit)


@word_router.get("/{word_id}", response_model=WordRead)
async def get_word(
    word_id: int,
    service: WordService = Depends(get_word_service),
) -> WordRead:
    return await service.get_word(word_id)


@word_router.post("", response_model=WordRead)
async def create_word(
    data: WordCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: WordService = Depends(get_word_service),
) -> WordRead:
    return await service.create_word(data, current_user.id)


@word_router.patch("/{word_id}", response_model=WordRead)
async def update_word(
    word_id: int,
    data: WordUpdate,
    current_user: UserOrm = Depends(get_current_user),
    service: WordService = Depends(get_word_service),
) -> WordRead:
    return await service.update_word(word_id, data, current_user.id)


@word_router.delete("/{word_id}", response_model=WordRead)
async def delete_word(
    word_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: WordService = Depends(get_word_service),
) -> WordRead:
    return await service.delete_word(word_id, current_user.id)
