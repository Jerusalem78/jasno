from unittest.mock import AsyncMock

import pytest

from core.enums import UserRole
from core.exceptions import CourseNotFoundException, CoursePermissionException, UserNotFoundException
from courses.schemas import CourseCreate, CourseUpdate
from courses.service import CourseService


def build_service(session, repository_mock, **methods):
    service = CourseService(session)
    service.repository = repository_mock(**methods)
    return service


@pytest.mark.asyncio
async def test_get_course_returns_course(entity_factory, async_session, repository_mock):
    service = build_service(async_session, repository_mock, get_by_id=AsyncMock(return_value=entity_factory(id=3)))
    result = await service.get_course(3)
    assert result.id == 3 and result.title == "Test title"


@pytest.mark.asyncio
async def test_get_course_missing_raises(async_session, repository_mock):
    with pytest.raises(CourseNotFoundException):
        await build_service(async_session, repository_mock).get_course(3)


@pytest.mark.asyncio
async def test_get_courses_returns_validated_results(entity_factory, async_session, repository_mock):
    service = build_service(async_session, repository_mock, get_all=AsyncMock(return_value=[entity_factory(id=1), entity_factory(id=2)]))
    assert [item.id for item in await service.get_courses()] == [1, 2]


@pytest.mark.asyncio
async def test_get_courses_passes_pagination(async_session, repository_mock):
    repo = repository_mock(get_all=AsyncMock(return_value=[]))
    assert await build_service(async_session, lambda **_: repo).get_courses(4, 8) == []
    repo.get_all.assert_awaited_once_with(offset=4, limit=8)


@pytest.mark.asyncio
async def test_create_course_returns_course_and_commits(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(id=5)
    service = build_service(async_session, repository_mock, create=AsyncMock(return_value=entity_factory(id=9)))
    data = CourseCreate(title="Test title", description="Test description", language="en", level="A1")
    result = await service.create_course(data, 5)
    assert result.id == 9
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_course_requires_existing_user(async_session, repository_mock):
    with pytest.raises(UserNotFoundException):
        await build_service(async_session, repository_mock).create_course(
            CourseCreate(title="Title", description="Description", language="en", level="A1"), 5
        )


@pytest.mark.asyncio
async def test_update_course_changes_owned_course(entity_factory, async_session, repository_mock):
    course = entity_factory(created_by_id=5)
    async_session.get.return_value = entity_factory(id=5)
    repo = repository_mock(get_by_id=AsyncMock(return_value=course), update=AsyncMock(return_value=entity_factory(title="Updated", created_by_id=5)))
    result = await build_service(async_session, lambda **_: repo).update_course(1, CourseUpdate(title="Updated"), 5)
    assert result.title == "Updated"
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_course_rejects_other_owner(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(id=2)
    service = build_service(async_session, repository_mock, get_by_id=AsyncMock(return_value=entity_factory(created_by_id=1)))
    with pytest.raises(CoursePermissionException):
        await service.update_course(1, CourseUpdate(title="Updated"), 2)


@pytest.mark.asyncio
async def test_admin_can_update_course(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(id=2, role=UserRole.ADMIN)
    repo = repository_mock(get_by_id=AsyncMock(return_value=entity_factory(created_by_id=1)), update=AsyncMock(return_value=entity_factory(title="Admin edit")))
    result = await build_service(async_session, lambda **_: repo).update_course(1, CourseUpdate(title="Admin edit"), 2)
    assert result.title == "Admin edit"


@pytest.mark.asyncio
async def test_delete_course_returns_deleted_course(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(id=5)
    repo = repository_mock(get_by_id=AsyncMock(return_value=entity_factory(created_by_id=5)), delete=AsyncMock(return_value=entity_factory(id=7)))
    result = await build_service(async_session, lambda **_: repo).delete_course(7, 5)
    assert result.id == 7
    async_session.commit.assert_awaited_once()
