from core.repository import BaseRepository 
from sqlalchemy import select

class TaskRepository(BaseRepository):

    def __init__(self, model, session):
        super().__init__(model, session)

    async def get_by_lesson_id(self, lesson_id : int):
        stmt = select(self.model).where(self.model.lesson_id == lesson_id).order_by(self.model.position)

        result = await self.session.scalars(stmt)
        return list(result.all())

    
