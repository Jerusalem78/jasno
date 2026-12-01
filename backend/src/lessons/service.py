from sqlalchemy.ext.asyncio import AsyncSession

from core.exceptions import CourseNotFoundException, LessonNotFoundException
from courses.models import CourseOrm
from lessons.models import LessonOrm
from lessons.repository import LessonRepository
from lessons.schemas import LessonCreate, LessonRead, LessonUpdate


class LessonService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = LessonRepository(LessonOrm, session)
        self.session = session

    async def get_lessons(self) -> list[LessonRead]:
        lessons = await self.repository.get_all()
        return [LessonRead.model_validate(lesson) for lesson in lessons]

    async def get_lesson(self, lesson_id: int) -> LessonRead:
        lesson = await self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        return LessonRead.model_validate(lesson)

    async def create_lesson(self, data: LessonCreate) -> LessonRead:
        course = await self.session.get(CourseOrm, data.course_id)
        if course is None:
            raise CourseNotFoundException()

        lesson = await self.repository.create(**data.model_dump())
        await self.session.commit()
        return LessonRead.model_validate(lesson)

    async def update_lesson(
        self,
        lesson_id: int,
        data: LessonUpdate,
    ) -> LessonRead:
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if not changes:
            return await self.get_lesson(lesson_id)

        lesson = await self.repository.update(lesson_id, **changes)
        if lesson is None:
            raise LessonNotFoundException()

        await self.session.commit()
        return LessonRead.model_validate(lesson)

    async def delete_lesson(self, lesson_id: int) -> LessonRead:
        lesson = await self.repository.delete(lesson_id)
        if lesson is None:
            raise LessonNotFoundException()

        await self.session.commit()
        return LessonRead.model_validate(lesson)