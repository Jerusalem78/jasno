from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import UserRole
from core.exceptions import (
    CourseNotFoundException,
    CoursePermissionException,
    UserNotFoundException,
)
from core.pagination import DEFAULT_PAGE_SIZE
from courses.models import CourseOrm
from courses.repository import CourseRepository
from courses.schemas import CourseCreate, CourseRead, CourseUpdate
from users.models import UserCourseOrm, UserOrm


class CourseService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = CourseRepository(session)
        self.session = session

    async def get_course(self, course_id: int) -> CourseRead:
        course = await self.repository.get_by_id(course_id)
        if course is None:
            raise CourseNotFoundException()
        return CourseRead.model_validate(course)

    async def get_courses(
        self,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[CourseRead]:
        courses = await self.repository.get_all(
            offset=offset,
            limit=limit,
        )
        return [CourseRead.model_validate(course) for course in courses]

    async def get_my_courses(self, user_id: int) -> list[CourseRead]:
        result = await self.session.scalars(
            select(CourseOrm)
            .join(UserCourseOrm, UserCourseOrm.course_id == CourseOrm.id)
            .where(UserCourseOrm.user_id == user_id)
            .order_by(CourseOrm.title)
        )
        return [CourseRead.model_validate(course) for course in result.all()]

    async def enroll_user(self, course_id: int, user_id: int) -> CourseRead:
        course = await self.repository.get_by_id(course_id)
        if course is None:
            raise CourseNotFoundException()
        if not course.is_published and course.created_by_id != user_id:
            raise CoursePermissionException()

        enrollment = await self.session.get(UserCourseOrm, (user_id, course_id))
        if enrollment is None:
            self.session.add(UserCourseOrm(user_id=user_id, course_id=course_id))
            await self.session.commit()
        return CourseRead.model_validate(course)

    async def unenroll_user(self, course_id: int, user_id: int) -> None:
        enrollment = await self.session.get(UserCourseOrm, (user_id, course_id))
        if enrollment is not None:
            await self.session.delete(enrollment)
            await self.session.commit()

    async def create_course(self, data: CourseCreate, user_id: int) -> CourseRead:
        await self._get_user(user_id)

        course = await self.repository.create(
            **data.model_dump(),
            created_by_id=user_id,
        )
        await self.session.commit()
        return CourseRead.model_validate(course)

    async def update_course(self, course_id: int, data: CourseUpdate, user_id: int) -> CourseRead:
        course = await self.repository.get_by_id(course_id)
        if course is None:
            raise CourseNotFoundException()
        current_user = await self._get_user(user_id)
        self._check_course_permission(course, current_user)

        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if not changes:
            return CourseRead.model_validate(course)

        course = await self.repository.update(course_id, **changes)
        if course is None:
            raise CourseNotFoundException()

        await self.session.commit()
        return CourseRead.model_validate(course)

    async def delete_course(self, course_id: int, user_id: int) -> CourseRead:
        course = await self.repository.get_by_id(course_id)
        if course is None:
            raise CourseNotFoundException()
        current_user = await self._get_user(user_id)
        self._check_course_permission(course, current_user)

        course = await self.repository.delete(course_id)
        if course is None:
            raise CourseNotFoundException()

        await self.session.commit()
        return CourseRead.model_validate(course)

    @staticmethod
    def _check_course_permission(course, current_user: UserOrm) -> None:
        if current_user.role != UserRole.ADMIN and course.created_by_id != current_user.id:
            raise CoursePermissionException()

    async def _get_user(self, user_id: int) -> UserOrm:
        user = await self.session.get(UserOrm, user_id)
        if user is None:
            raise UserNotFoundException()
        return user
