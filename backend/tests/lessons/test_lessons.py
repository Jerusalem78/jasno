from unittest.mock import AsyncMock

import pytest

from core.enums import UserRole
from core.exceptions import CourseNotFoundException, Forbidden, LessonNotFoundException, UserNotFoundException
from lessons.schemas import LessonCreate, LessonUpdate
from lessons.service import LessonService


def build(session, repository_mock, **methods):
    service = LessonService(session)
    service.repository = repository_mock(**methods)
    return service


def lesson_data(course_id=1):
    return LessonCreate(title="Lesson", description="Description", position=1, course_id=course_id)


@pytest.mark.asyncio
async def test_get_lesson_returns_read_schema(entity_factory, async_session, repository_mock):
    result = await build(async_session, repository_mock, get_by_id=AsyncMock(return_value=entity_factory())).get_lesson(1)
    assert result.id == 1 and result.title == "Test title"


@pytest.mark.asyncio
async def test_get_lesson_missing_raises(async_session, repository_mock):
    with pytest.raises(LessonNotFoundException):
        await build(async_session, repository_mock).get_lesson(1)


@pytest.mark.asyncio
async def test_get_lessons_returns_list(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_all=AsyncMock(return_value=[entity_factory(id=1), entity_factory(id=2)]))
    assert [item.id for item in await service.get_lessons()] == [1, 2]


@pytest.mark.asyncio
async def test_get_lessons_forwards_pagination(async_session, repository_mock):
    repo = repository_mock(get_all=AsyncMock(return_value=[]))
    assert await build(async_session, lambda **_: repo).get_lessons(offset=2, limit=5) == []
    repo.get_all.assert_awaited_once_with(offset=2, limit=5)


@pytest.mark.asyncio
async def test_create_lesson_returns_created_lesson(entity_factory, async_session, repository_mock):
    async_session.get.side_effect = [entity_factory(created_by_id=4), entity_factory(id=4)]
    service = build(async_session, repository_mock, create=AsyncMock(return_value=entity_factory()))
    result = await service.create_lesson(lesson_data(), 4)
    assert result.id == 1
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_lesson_missing_course_raises(async_session, repository_mock):
    async_session.get.return_value = None
    with pytest.raises(CourseNotFoundException):
        await build(async_session, repository_mock).create_lesson(lesson_data(), 4)


@pytest.mark.asyncio
async def test_create_lesson_missing_user_raises(entity_factory, async_session, repository_mock):
    async_session.get.side_effect = [entity_factory(created_by_id=4), None]
    with pytest.raises(UserNotFoundException):
        await build(async_session, repository_mock).create_lesson(lesson_data(), 4)


@pytest.mark.asyncio
async def test_create_lesson_rejects_non_owner(entity_factory, async_session, repository_mock):
    async_session.get.side_effect = [entity_factory(created_by_id=1), entity_factory(id=2)]
    with pytest.raises(Forbidden):
        await build(async_session, repository_mock).create_lesson(lesson_data(), 2)


@pytest.mark.asyncio
async def test_update_lesson_returns_updated_lesson(entity_factory, async_session, repository_mock):
    lesson = entity_factory(course_id=1)
    async_session.get.side_effect = [entity_factory(created_by_id=4), entity_factory(id=4)]
    repo = repository_mock(get_by_id=AsyncMock(return_value=lesson), update=AsyncMock(return_value=entity_factory(title="Updated")))
    result = await build(async_session, lambda **_: repo).update_lesson(1, LessonUpdate(title="Updated"), 4)
    assert result.title == "Updated"
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_admin_can_delete_lesson(entity_factory, async_session, repository_mock):
    async_session.get.side_effect = [entity_factory(created_by_id=1), entity_factory(id=2, role=UserRole.ADMIN)]
    repo = repository_mock(get_by_id=AsyncMock(return_value=entity_factory(course_id=1)), delete=AsyncMock(return_value=entity_factory()))
    result = await build(async_session, lambda **_: repo).delete_lesson(1, 2)
    assert result.id == 1
