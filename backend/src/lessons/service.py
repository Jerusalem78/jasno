from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import UserRole
from core.exceptions import (
    CourseNotFoundException,
    Forbidden,
    LessonNotFoundException,
    UserNotFoundException,
)
from core.pagination import DEFAULT_PAGE_SIZE
from courses.models import CourseOrm
from lessons.models import LessonOrm
from lessons.repository import LessonRepository
from lessons.schemas import LessonCreate, LessonRead, LessonUpdate
from users.models import UserOrm


class LessonService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = LessonRepository(LessonOrm, session)
        self.session = session

    async def get_lessons(
        self,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[LessonRead]:
        lessons = await self.repository.get_all(
            offset=offset,
            limit=limit,
        )
        return [LessonRead.model_validate(lesson) for lesson in lessons]

    async def get_lesson(self, lesson_id: int) -> LessonRead:
        lesson = await self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        return LessonRead.model_validate(lesson)

    async def create_lesson(self, data: LessonCreate, user_id: int) -> LessonRead:
        course = await self.session.get(CourseOrm, data.course_id)
        if course is None:
            raise CourseNotFoundException()
        user = await self._get_user(user_id)
        self._check_course_permission(course, user)

        lesson = await self.repository.create(**data.model_dump())
        await self.session.commit()
        return LessonRead.model_validate(lesson)

    async def update_lesson(
        self,
        lesson_id: int,
        data: LessonUpdate,
        user_id: int,
    ) -> LessonRead:
        lesson = await self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        course = await self.session.get(CourseOrm, lesson.course_id)
        if course is None:
            raise CourseNotFoundException()
        user = await self._get_user(user_id)
        self._check_course_permission(course, user)

        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if not changes:
            return LessonRead.model_validate(lesson)

        lesson = await self.repository.update(lesson_id, **changes)
        if lesson is None:
            raise LessonNotFoundException()

        await self.session.commit()
        return LessonRead.model_validate(lesson)

    async def delete_lesson(self, lesson_id: int, user_id: int) -> LessonRead:
        lesson = await self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        course = await self.session.get(CourseOrm, lesson.course_id)
        if course is None:
            raise CourseNotFoundException()
        user = await self._get_user(user_id)
        self._check_course_permission(course, user)

        lesson = await self.repository.delete(lesson_id)
        if lesson is None:
            raise LessonNotFoundException()

        await self.session.commit()
        return LessonRead.model_validate(lesson)

    async def _get_user(self, user_id: int) -> UserOrm:
        user = await self.session.get(UserOrm, user_id)
        if user is None:
            raise UserNotFoundException()
        return user

    @staticmethod
    def _check_course_permission(course: CourseOrm, user: UserOrm) -> None:
        if user.role != UserRole.ADMIN and course.created_by_id != user.id:
            raise Forbidden()
