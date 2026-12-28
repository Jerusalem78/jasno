from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import UserRole
from core.exceptions import Forbidden, UserNotFoundException, WordNotFoundException
from core.pagination import DEFAULT_PAGE_SIZE
from users.models import UserOrm
from words.repository import WordRepository
from words.schemas import WordCreate, WordRead, WordUpdate


class WordService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = WordRepository(session)
        self.session = session

    async def get_words(
        self,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[WordRead]:
        words = await self.repository.get_all(offset=offset, limit=limit)
        return [WordRead.model_validate(word) for word in words]

    async def get_word(self, word_id: int) -> WordRead:
        word = await self.repository.get_by_id(word_id)
        if word is None:
            raise WordNotFoundException()
        return WordRead.model_validate(word)

    async def create_word(self, data: WordCreate, user_id: int) -> WordRead:
        await self._require_admin(user_id)
        word = await self.repository.create(**data.model_dump())
        await self.session.commit()
        return WordRead.model_validate(word)

    async def update_word(
        self,
        word_id: int,
        data: WordUpdate,
        user_id: int,
    ) -> WordRead:
        await self._require_admin(user_id)
        word = await self.repository.get_by_id(word_id)
        if word is None:
            raise WordNotFoundException()

        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if not changes:
            return WordRead.model_validate(word)

        word = await self.repository.update(word_id, **changes)
        if word is None:
            raise WordNotFoundException()

        await self.session.commit()
        return WordRead.model_validate(word)

    async def delete_word(self, word_id: int, user_id: int) -> WordRead:
        await self._require_admin(user_id)
        word = await self.repository.delete(word_id)
        if word is None:
            raise WordNotFoundException()

        await self.session.commit()
        return WordRead.model_validate(word)

    async def _require_admin(self, user_id: int) -> None:
        user = await self.session.get(UserOrm, user_id)
        if user is None:
            raise UserNotFoundException()
        if user.role != UserRole.ADMIN:
            raise Forbidden()
