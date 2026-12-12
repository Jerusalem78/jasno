from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import WordLearningStatus
from core.pagination import DEFAULT_PAGE_SIZE
from words.models import UserWordOrm


class UserWordRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_user_and_word(
        self,
        user_id: int,
        word_id: int,
    ) -> UserWordOrm | None:
        stmt = (
            select(UserWordOrm)
            .options(selectinload(UserWordOrm.word))
            .where(
                UserWordOrm.user_id == user_id,
                UserWordOrm.word_id == word_id,
            )
        )
        return await self.session.scalar(stmt)

    async def get_for_user(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
        status: WordLearningStatus | None = None,
    ) -> list[UserWordOrm]:
        stmt = (
            select(UserWordOrm)
            .options(selectinload(UserWordOrm.word))
            .where(UserWordOrm.user_id == user_id)
            .order_by(UserWordOrm.created_at.desc(), UserWordOrm.word_id)
            .offset(offset)
            .limit(limit)
        )
        if status is not None:
            stmt = stmt.where(UserWordOrm.status == status)
        result = await self.session.scalars(stmt)
        return list(result.all())

    async def create(self, user_id: int, word) -> UserWordOrm:
        progress = UserWordOrm(user_id=user_id, word=word)
        self.session.add(progress)
        await self.session.flush()
        return progress
