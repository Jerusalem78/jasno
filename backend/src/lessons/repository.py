from core.repository import BaseRepository


class LessonRepository(BaseRepository):
    def __init__(self, model, session):
        super().__init__(model, session)
