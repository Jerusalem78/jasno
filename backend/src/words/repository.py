from core.repository import BaseRepository
from words.models import WordOrm


class WordRepository(BaseRepository):
    def __init__(self, session):
        super().__init__(WordOrm, session)
