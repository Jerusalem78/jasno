from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from authentication.security import get_current_user
from tasks.attempt_service import TaskAttemptService
from tasks.schemas import (
    TaskAttemptCreate,
    TaskAttemptRead,
    TaskCreate,
    TaskRead,
    TaskUpdate,
)
from tasks.service import TaskService
from users.models import UserOrm


task_router = APIRouter(tags=["tasks"])


def get_task_service(session: AsyncSession = Depends(get_db)) -> TaskService:
    return TaskService(session=session)


def get_task_attempt_service(
    session: AsyncSession = Depends(get_db),
) -> TaskAttemptService:
    return TaskAttemptService(session)


@task_router.post("/tasks/{task_id}/attempts", response_model=TaskAttemptRead)
async def submit_task_attempt(
    task_id: int,
    data: TaskAttemptCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: TaskAttemptService = Depends(get_task_attempt_service),
) -> TaskAttemptRead:
    return await service.submit_attempt(current_user.id, task_id, data)


@task_router.get("/tasks/{task_id}/attempts/me", response_model=list[TaskAttemptRead])
async def get_my_task_attempts(
    task_id: int,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: UserOrm = Depends(get_current_user),
    service: TaskAttemptService = Depends(get_task_attempt_service),
) -> list[TaskAttemptRead]:
    return await service.get_my_attempts(
        user_id=current_user.id,
        task_id=task_id,
        offset=offset,
        limit=limit,
    )


@task_router.get("/tasks/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.get_task(task_id=task_id)


@task_router.get("/lessons/{lesson_id}/tasks", response_model=list[TaskRead])
async def get_tasks(
    lesson_id: int,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: TaskService = Depends(get_task_service),
) -> list[TaskRead]:
    return await service.get_tasks(lesson_id=lesson_id, offset=offset, limit=limit)


@task_router.post("/lessons/{lesson_id}/tasks", response_model=TaskRead)
async def create_task(
    lesson_id: int,
    data: TaskCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.create_task(lesson_id=lesson_id, data=data, user_id=current_user.id)


@task_router.patch("/tasks/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    data: TaskUpdate,
    current_user: UserOrm = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.update_task(task_id=task_id, user_id=current_user.id, changes=data)


@task_router.delete("/tasks/{task_id}", response_model=TaskRead)
async def delete_task(
    task_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: TaskService = Depends(get_task_service),
) -> TaskRead:
    return await service.delete_task(task_id=task_id, user_id=current_user.id)
