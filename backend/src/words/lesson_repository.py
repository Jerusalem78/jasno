from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from core.pagination import DEFAULT_PAGE_SIZE
from words.models import LessonWordOrm


class LessonWordRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_lesson(
        self,
        lesson_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[LessonWordOrm]:
        stmt = (
            select(LessonWordOrm)
            .options(selectinload(LessonWordOrm.word))
            .where(LessonWordOrm.lesson_id == lesson_id)
            .order_by(LessonWordOrm.position, LessonWordOrm.word_id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.scalars(stmt)
        return list(result.all())

    async def get_by_lesson_and_word(
        self,
        lesson_id: int,
        word_id: int,
    ) -> LessonWordOrm | None:
        stmt = (
            select(LessonWordOrm)
            .options(selectinload(LessonWordOrm.word))
            .where(
                LessonWordOrm.lesson_id == lesson_id,
                LessonWordOrm.word_id == word_id,
            )
        )
        return await self.session.scalar(stmt)

    async def create(
        self,
        lesson_id: int,
        word,
        position: int,
    ) -> LessonWordOrm:
        link = LessonWordOrm(
            lesson_id=lesson_id,
            word=word,
            position=position,
        )
        self.session.add(link)
        await self.session.flush()
        return link
