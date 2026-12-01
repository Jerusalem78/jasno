from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from tasks.schemas import TaskCreate, TaskRead, TaskUpdate
from tasks.service import TaskService


task_router = APIRouter(tags=["tasks"])


def get_task_service(session: AsyncSession = Depends(get_db)) -> TaskService:
    return TaskService(session=session)


@task_router.get("/tasks/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.get_task(task_id=task_id)


@task_router.get("/lessons/{lesson_id}/tasks", response_model=list[TaskRead])
async def get_tasks(
    lesson_id: int,
    service: TaskService = Depends(get_task_service),
) -> list[TaskRead]:
    return await service.get_tasks(lesson_id=lesson_id)


@task_router.post("/lessons/{lesson_id}/tasks", response_model=TaskRead)
async def create_task(
    lesson_id: int,
    data: TaskCreate,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.create_task(lesson_id=lesson_id, data=data)


@task_router.patch("/tasks/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    user_id: int,
    data: TaskUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.update_task(task_id=task_id, user_id=user_id, changes=data)


@task_router.delete("/tasks/{task_id}", response_model=TaskRead)
async def delete_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.delete_task(task_id=task_id)
