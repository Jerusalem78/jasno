from sqlalchemy import select

from core.pagination import DEFAULT_PAGE_SIZE
from core.repository import BaseRepository


class TaskRepository(BaseRepository):

    def __init__(self, model, session):
        super().__init__(model, session)

    async def get_by_lesson_id(
        self,
        lesson_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ):
        stmt = (
            select(self.model)
            .where(self.model.lesson_id == lesson_id)
            .order_by(self.model.position, self.model.id)
            .offset(offset)
            .limit(limit)
        )

        result = await self.session.scalars(stmt)
        return list(result.all())

    
