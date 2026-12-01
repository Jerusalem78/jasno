from core.exceptions import TaskNotFoundException, UserNotFoundException, Forbidden, LessonNotFoundException
from tasks.repository import TaskRepository
from core.enums import UserRole
from lessons.models import LessonOrm
from lessons.repository import LessonRepository
from users.repository import UserRepository
from users.models import UserOrm
from tasks.models import TaskOrm
from sqlalchemy.ext.asyncio import AsyncSession
from tasks.schemas import TaskRead, TaskCreate, TaskUpdate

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

    async def get_tasks(self, lesson_id : int):
        tasks = await self.repository.get_by_lesson_id(lesson_id)
        return [TaskRead.model_validate(task) for task in tasks]

    async def create_task(self, lesson_id: int, data: TaskCreate):
        lesson = await self.lesson_repository.get_by_id(lesson_id)
        if not lesson:
            raise LessonNotFoundException()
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
        if not lesson:
            raise LessonNotFoundException()
        if user.role != UserRole.ADMIN: # мб потом и создателю
            raise Forbidden()
        result = await self.repository.update(task_id, **changes.model_dump(exclude_unset=True, exclude_none=True))
        await self.session.commit()
        return TaskRead.model_validate(result)


    async def delete_task(self, task_id):
        tasks = await self.repository.get_by_id(task_id)
        if not tasks:
            raise TaskNotFoundException()
        result = await self.repository.delete(task_id)
        await self.session.commit()
        return TaskRead.model_validate(result)
         

        



    
