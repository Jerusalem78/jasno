from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import UserRole
from core.exceptions import (
    CourseNotFoundException,
    Forbidden,
    LessonNotFoundException,
    TaskNotFoundException,
    UserNotFoundException,
)
from core.pagination import DEFAULT_PAGE_SIZE
from courses.models import CourseOrm
from lessons.models import LessonOrm
from lessons.repository import LessonRepository
from tasks.models import TaskOrm
from tasks.repository import TaskRepository
from tasks.schemas import TaskCreate, TaskRead, TaskUpdate
from users.models import UserOrm
from users.repository import UserRepository


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = TaskRepository(TaskOrm, session)
        self.session = session
        self.lesson_repository = LessonRepository(LessonOrm, session)
        self.user_repository = UserRepository(UserOrm, session)

    async def get_task(self, task_id : int):
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise TaskNotFoundException()
        return TaskRead.model_validate(task)

    async def get_tasks(
        self,
        lesson_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ):
        tasks = await self.repository.get_by_lesson_id(
            lesson_id,
            offset=offset,
            limit=limit,
        )
        return [TaskRead.model_validate(task) for task in tasks]

    async def create_task(self, lesson_id: int, data: TaskCreate, user_id: int):
        lesson = await self.lesson_repository.get_by_id(lesson_id)
        if not lesson:
            raise LessonNotFoundException()
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException()
        await self._check_lesson_permission(lesson, user)
        result = await self.repository.create(
            **data.model_dump(),
            lesson_id=lesson_id,
        )
        await self.session.commit()
        return TaskRead.model_validate(result)


    async def update_task(self, task_id : int, user_id : int, changes : TaskUpdate):
        user = await self.user_repository.get_by_id(user_id)
        if not user:
            raise UserNotFoundException()
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise TaskNotFoundException()
        lesson = await self.lesson_repository.get_by_id(task.lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        await self._check_lesson_permission(lesson, user)
        result = await self.repository.update(task_id, **changes.model_dump(exclude_unset=True, exclude_none=True))
        await self.session.commit()
        return TaskRead.model_validate(result)


    async def delete_task(self, task_id: int, user_id: int):
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException()
        tasks = await self.repository.get_by_id(task_id)
        if not tasks:
            raise TaskNotFoundException()
        lesson = await self.lesson_repository.get_by_id(tasks.lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        await self._check_lesson_permission(lesson, user)
        result = await self.repository.delete(task_id)
        await self.session.commit()
        return TaskRead.model_validate(result)

    async def _check_lesson_permission(self, lesson: LessonOrm, user: UserOrm) -> None:
        course = await self.session.get(CourseOrm, lesson.course_id)
        if course is None:
            raise CourseNotFoundException()
        if user.role != UserRole.ADMIN and course.created_by_id != user.id:
            raise Forbidden()
         

        



    
