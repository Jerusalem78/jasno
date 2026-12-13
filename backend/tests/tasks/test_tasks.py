from unittest.mock import AsyncMock

import pytest

from core.enums import UserRole
from core.exceptions import Forbidden, LessonNotFoundException, TaskNotFoundException, UserNotFoundException
from tasks.schemas import TaskCreate, TaskUpdate
from tasks.service import TaskService


def build(session, repository_mock, **methods):
    service = TaskService(session)
    service.repository = repository_mock(**methods)
    service.lesson_repository = repository_mock()
    service.user_repository = repository_mock()
    return service


def new_task():
    return TaskCreate(type="multiple_choice", question="Choose", content={"options": ["a"]}, position=1, correct_answer={"answer": "a"})


@pytest.mark.asyncio
async def test_get_task_returns_result(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_id=AsyncMock(return_value=entity_factory()))
    assert (await service.get_task(1)).id == 1


@pytest.mark.asyncio
async def test_get_task_missing_raises(async_session, repository_mock):
    with pytest.raises(TaskNotFoundException):
        await build(async_session, repository_mock).get_task(1)


@pytest.mark.asyncio
async def test_get_tasks_returns_lesson_tasks(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_lesson_id=AsyncMock(return_value=[entity_factory(id=1), entity_factory(id=2)]))
    assert [task.id for task in await service.get_tasks(1)] == [1, 2]


@pytest.mark.asyncio
async def test_get_tasks_forwards_pagination(async_session, repository_mock):
    service = build(async_session, repository_mock)
    await service.get_tasks(5, offset=2, limit=4)
    service.repository.get_by_lesson_id.assert_awaited_once_with(5, offset=2, limit=4)


@pytest.mark.asyncio
async def test_create_task_returns_and_commits(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, create=AsyncMock(return_value=entity_factory()))
    service.lesson_repository.get_by_id.return_value = entity_factory(course_id=3)
    service.user_repository.get_by_id.return_value = entity_factory(id=7)
    async_session.get.return_value = entity_factory(created_by_id=7)
    result = await service.create_task(3, new_task(), 7)
    assert result.id == 1
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_task_missing_lesson_raises(async_session, repository_mock):
    with pytest.raises(LessonNotFoundException):
        await build(async_session, repository_mock).create_task(3, new_task(), 7)


@pytest.mark.asyncio
async def test_create_task_missing_user_raises(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock)
    service.lesson_repository.get_by_id.return_value = entity_factory(course_id=3)
    with pytest.raises(UserNotFoundException):
        await service.create_task(3, new_task(), 7)


@pytest.mark.asyncio
async def test_create_task_rejects_non_owner(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock)
    service.lesson_repository.get_by_id.return_value = entity_factory(course_id=3)
    service.user_repository.get_by_id.return_value = entity_factory(id=7)
    async_session.get.return_value = entity_factory(created_by_id=8)
    with pytest.raises(Forbidden):
        await service.create_task(3, new_task(), 7)


@pytest.mark.asyncio
async def test_admin_can_create_task(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, create=AsyncMock(return_value=entity_factory()))
    service.lesson_repository.get_by_id.return_value = entity_factory(course_id=3)
    service.user_repository.get_by_id.return_value = entity_factory(id=7, role=UserRole.ADMIN)
    async_session.get.return_value = entity_factory(created_by_id=8)
    assert (await service.create_task(3, new_task(), 7)).id == 1


@pytest.mark.asyncio
async def test_update_task_missing_user_raises(async_session, repository_mock):
    with pytest.raises(UserNotFoundException):
        await build(async_session, repository_mock).update_task(1, 7, TaskUpdate(question="Updated"))


@pytest.mark.asyncio
async def test_update_task_returns_updated_task(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, update=AsyncMock(return_value=entity_factory(question="Updated")))
    service.user_repository.get_by_id.return_value = entity_factory(id=7)
    service.repository.get_by_id.return_value = entity_factory(lesson_id=3)
    service.lesson_repository.get_by_id.return_value = entity_factory(course_id=4)
    async_session.get.return_value = entity_factory(created_by_id=7)
    result = await service.update_task(1, 7, TaskUpdate(question="Updated"))
    assert result.question == "Updated"
    async_session.commit.assert_awaited_once()
