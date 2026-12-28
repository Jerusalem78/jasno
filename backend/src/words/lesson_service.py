from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import UserRole
from core.exceptions import (
    CourseNotFoundException,
    Forbidden,
    LessonNotFoundException,
    LessonWordNotFoundException,
    UserNotFoundException,
    WordNotFoundException,
)
from core.pagination import DEFAULT_PAGE_SIZE
from courses.models import CourseOrm
from lessons.models import LessonOrm
from users.models import UserOrm
from words.lesson_repository import LessonWordRepository
from words.models import WordOrm
from words.schemas import LessonWordCreate, LessonWordRead


class LessonWordService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = LessonWordRepository(session)

    async def get_lesson_words(
        self,
        lesson_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[LessonWordRead]:
        await self._get_lesson(lesson_id)
        links = await self.repository.get_for_lesson(
            lesson_id=lesson_id,
            offset=offset,
            limit=limit,
        )
        return [LessonWordRead.model_validate(link) for link in links]

    async def add_word_to_lesson(
        self,
        lesson_id: int,
        data: LessonWordCreate,
        user_id: int,
    ) -> LessonWordRead:
        await self._check_permission(lesson_id, user_id)
        link = await self.repository.get_by_lesson_and_word(lesson_id, data.word_id)
        if link is not None:
            if link.position != data.position:
                link.position = data.position
                await self.session.commit()
            return LessonWordRead.model_validate(link)

        word = await self.session.get(WordOrm, data.word_id)
        if word is None:
            raise WordNotFoundException()

        link = await self.repository.create(lesson_id, word, data.position)
        await self.session.commit()
        return LessonWordRead.model_validate(link)

    async def remove_word_from_lesson(
        self,
        lesson_id: int,
        word_id: int,
        user_id: int,
    ) -> None:
        await self._check_permission(lesson_id, user_id)
        link = await self.repository.get_by_lesson_and_word(lesson_id, word_id)
        if link is None:
            raise LessonWordNotFoundException()

        await self.session.delete(link)
        await self.session.commit()

    async def _get_lesson(self, lesson_id: int) -> LessonOrm:
        lesson = await self.session.get(LessonOrm, lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        return lesson

    async def _check_permission(self, lesson_id: int, user_id: int) -> None:
        lesson = await self._get_lesson(lesson_id)
        course = await self.session.get(CourseOrm, lesson.course_id)
        if course is None:
            raise CourseNotFoundException()
        user = await self.session.get(UserOrm, user_id)
        if user is None:
            raise UserNotFoundException()
        if user.role != UserRole.ADMIN and course.created_by_id != user.id:
            raise Forbidden()
