from unittest.mock import AsyncMock

import pytest

from core.enums import LessonProgressStatus
from core.exceptions import LessonNotFoundException
from lessons.progress_service import LessonProgressService


def build(async_session, repository_mock, **methods):
    service = LessonProgressService(async_session)
    service.repository = repository_mock(**methods)
    return service


@pytest.mark.asyncio
async def test_get_my_progress_returns_progress_list(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    progress = entity_factory(status=LessonProgressStatus.IN_PROGRESS)
    repo = repository_mock(get_for_user=AsyncMock(return_value=[progress]))
    result = await build(async_session, lambda **_: repo).get_my_progress(1)
    assert len(result) == 1 and result[0].status == LessonProgressStatus.IN_PROGRESS


@pytest.mark.asyncio
async def test_get_lesson_progress_defaults_to_not_started(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    result = await build(async_session, repository_mock).get_lesson_progress(1, 2)
    assert result.lesson_id == 2 and result.status == LessonProgressStatus.NOT_STARTED


@pytest.mark.asyncio
async def test_get_lesson_progress_returns_saved_status(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    progress = entity_factory(status=LessonProgressStatus.COMPLETED)
    repo = repository_mock(get_by_user_and_lesson=AsyncMock(return_value=progress))
    result = await build(async_session, lambda **_: repo).get_lesson_progress(1, 1)
    assert result.status == LessonProgressStatus.COMPLETED


@pytest.mark.asyncio
async def test_get_progress_for_missing_lesson_raises(async_session, repository_mock):
    async_session.get.return_value = None
    with pytest.raises(LessonNotFoundException):
        await build(async_session, repository_mock).get_lesson_progress(1, 99)


@pytest.mark.asyncio
async def test_start_lesson_creates_in_progress(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    result = await build(async_session, repository_mock).start_lesson(3, 1)
    assert result.status == LessonProgressStatus.IN_PROGRESS and result.started_at is not None
    assert len(async_session.added) == 1
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_start_lesson_keeps_completed_progress(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    progress = entity_factory(status=LessonProgressStatus.COMPLETED)
    repo = repository_mock(get_by_user_and_lesson=AsyncMock(return_value=progress))
    result = await build(async_session, lambda **_: repo).start_lesson(1, 1)
    assert result.status == LessonProgressStatus.COMPLETED
    async_session.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_start_lesson_sets_missing_started_at(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    progress = entity_factory(status=LessonProgressStatus.NOT_STARTED, started_at=None)
    repo = repository_mock(get_by_user_and_lesson=AsyncMock(return_value=progress))
    result = await build(async_session, lambda **_: repo).start_lesson(1, 1)
    assert result.status == LessonProgressStatus.IN_PROGRESS and result.started_at is not None


@pytest.mark.asyncio
async def test_complete_lesson_creates_completed_progress(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    result = await build(async_session, repository_mock).complete_lesson(1, 1)
    assert result.status == LessonProgressStatus.COMPLETED
    assert result.started_at is not None and result.completed_at is not None


@pytest.mark.asyncio
async def test_complete_lesson_updates_existing_progress(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory()
    progress = entity_factory(status=LessonProgressStatus.IN_PROGRESS, started_at=None, completed_at=None)
    repo = repository_mock(get_by_user_and_lesson=AsyncMock(return_value=progress))
    result = await build(async_session, lambda **_: repo).complete_lesson(1, 1)
    assert result.status == LessonProgressStatus.COMPLETED and result.completed_at is not None


@pytest.mark.asyncio
async def test_complete_lesson_rejects_missing_lesson(async_session, repository_mock):
    async_session.get.return_value = None
    with pytest.raises(LessonNotFoundException):
        await build(async_session, repository_mock).complete_lesson(1, 99)
