from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import WordLearningStatus
from core.exceptions import UserWordNotFoundException, WordNotFoundException
from core.pagination import DEFAULT_PAGE_SIZE
from words.models import WordOrm
from words.schemas import UserWordRead, WordAnswerCreate
from words.user_repository import UserWordRepository


class UserWordService:
    REPETITION_CORRECT_ANSWERS = 6

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = UserWordRepository(session)

    async def get_my_words(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
        status: WordLearningStatus | None = None,
    ) -> list[UserWordRead]:
        progresses = await self.repository.get_for_user(
            user_id=user_id,
            offset=offset,
            limit=limit,
            status=status,
        )
        return [UserWordRead.model_validate(progress) for progress in progresses]

    async def save_word(self, user_id: int, word_id: int) -> UserWordRead:
        existing = await self.repository.get_by_user_and_word(user_id, word_id)
        if existing is not None:
            return UserWordRead.model_validate(existing)

        word = await self.session.get(WordOrm, word_id)
        if word is None:
            raise WordNotFoundException()

        progress = await self.repository.create(user_id, word)
        await self.session.commit()
        return UserWordRead.model_validate(progress)

    async def remove_word(self, user_id: int, word_id: int) -> None:
        progress = await self.repository.get_by_user_and_word(user_id, word_id)
        if progress is None:
            raise UserWordNotFoundException()

        await self.session.delete(progress)
        await self.session.commit()

    async def answer_word(
        self,
        user_id: int,
        word_id: int,
        data: WordAnswerCreate,
    ) -> UserWordRead:
        progress = await self.repository.get_by_user_and_word(user_id, word_id)
        if progress is None:
            raise UserWordNotFoundException()

        progress.review_count += 1
        progress.last_reviewed_at = datetime.now(UTC)
        if data.is_correct:
            if progress.status == WordLearningStatus.UNKNOWN:
                progress.status = WordLearningStatus.LEARNING
                progress.correct_streak = 0
            elif progress.status == WordLearningStatus.LEARNING:
                progress.status = WordLearningStatus.REPETITION
                progress.correct_streak = 0
            elif progress.status == WordLearningStatus.REPETITION:
                progress.correct_streak += 1
                if progress.correct_streak >= self.REPETITION_CORRECT_ANSWERS:
                    progress.status = WordLearningStatus.LEARNED

        else:
            progress.correct_streak = 0
            if progress.status == WordLearningStatus.LEARNED:
                progress.status = WordLearningStatus.REPETITION

        await self.session.commit()
        return UserWordRead.model_validate(progress)
