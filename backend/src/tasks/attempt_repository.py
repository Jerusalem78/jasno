from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.pagination import DEFAULT_PAGE_SIZE
from tasks.models import UserTaskAttemptOrm


class TaskAttemptRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        user_id: int,
        task_id: int,
        user_answer: dict,
        is_correct: bool,
    ) -> UserTaskAttemptOrm:
        attempt = UserTaskAttemptOrm(
            user_id=user_id,
            task_id=task_id,
            user_answer=user_answer,
            is_correct=is_correct,
        )
        self.session.add(attempt)
        await self.session.flush()
        return attempt

    async def get_for_user_and_task(
        self,
        user_id: int,
        task_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[UserTaskAttemptOrm]:
        stmt = (
            select(UserTaskAttemptOrm)
            .where(
                UserTaskAttemptOrm.user_id == user_id,
                UserTaskAttemptOrm.task_id == task_id,
            )
            .order_by(UserTaskAttemptOrm.created_at.desc(), UserTaskAttemptOrm.id.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.scalars(stmt)
        return list(result.all())
