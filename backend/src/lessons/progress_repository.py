from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.pagination import DEFAULT_PAGE_SIZE
from lessons.models import UserLessonProgressOrm


class LessonProgressRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_user_and_lesson(
        self,
        user_id: int,
        lesson_id: int,
    ) -> UserLessonProgressOrm | None:
        return await self.session.get(
            UserLessonProgressOrm,
            (user_id, lesson_id),
        )

    async def get_for_user(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[UserLessonProgressOrm]:
        stmt = (
            select(UserLessonProgressOrm)
            .where(UserLessonProgressOrm.user_id == user_id)
            .order_by(UserLessonProgressOrm.lesson_id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.scalars(stmt)
        return list(result.all())
