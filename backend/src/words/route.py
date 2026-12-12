from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.security import get_current_user
from core.database import get_db
from users.models import UserOrm
from words.schemas import WordCreate, WordRead, WordUpdate
from words.service import WordService


word_router = APIRouter(prefix="/words", tags=["words"])


def get_word_service(session: AsyncSession = Depends(get_db)) -> WordService:
    return WordService(session)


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
