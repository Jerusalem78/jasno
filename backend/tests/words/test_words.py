from unittest.mock import AsyncMock

import pytest

from core.enums import UserRole
from core.exceptions import Forbidden, UserNotFoundException, WordNotFoundException
from words.schemas import WordCreate, WordUpdate
from words.service import WordService


def build(session, repository_mock, **methods):
    service = WordService(session)
    service.repository = repository_mock(**methods)
    return service


@pytest.mark.asyncio
async def test_get_words_returns_word_reads(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_all=AsyncMock(return_value=[entity_factory(id=1), entity_factory(id=2)]))
    assert [word.id for word in await service.get_words()] == [1, 2]


@pytest.mark.asyncio
async def test_get_words_passes_pagination(async_session, repository_mock):
    repo = repository_mock(get_all=AsyncMock(return_value=[]))
    await build(async_session, lambda **_: repo).get_words(offset=4, limit=6)
    repo.get_all.assert_awaited_once_with(offset=4, limit=6)


@pytest.mark.asyncio
async def test_get_word_returns_word(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_id=AsyncMock(return_value=entity_factory(word="hello")))
    result = await service.get_word(1)
    assert result.word == "hello" and result.translation == "привет"


@pytest.mark.asyncio
async def test_get_word_missing_raises(async_session, repository_mock):
    with pytest.raises(WordNotFoundException):
        await build(async_session, repository_mock).get_word(1)


@pytest.mark.asyncio
async def test_create_word_requires_admin(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(role=UserRole.ADMIN)
    service = build(async_session, repository_mock, create=AsyncMock(return_value=entity_factory()))
    data = WordCreate(word="hello", translation="привет")
    result = await service.create_word(data, 1)
    assert result.word == "hello"
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_word_rejects_student(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(role=UserRole.STUDENT)
    with pytest.raises(Forbidden):
        await build(async_session, repository_mock).create_word(WordCreate(word="hello", translation="привет"), 1)


@pytest.mark.asyncio
async def test_create_word_rejects_missing_user(async_session, repository_mock):
    with pytest.raises(UserNotFoundException):
        await build(async_session, repository_mock).create_word(WordCreate(word="hello", translation="привет"), 1)


@pytest.mark.asyncio
async def test_update_word_returns_updated_value(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(role=UserRole.ADMIN)
    repo = repository_mock(get_by_id=AsyncMock(return_value=entity_factory()), update=AsyncMock(return_value=entity_factory(translation="здравствуй")))
    result = await build(async_session, lambda **_: repo).update_word(1, WordUpdate(translation="здравствуй"), 1)
    assert result.translation == "здравствуй"


@pytest.mark.asyncio
async def test_update_word_missing_raises(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(role=UserRole.ADMIN)
    with pytest.raises(WordNotFoundException):
        await build(async_session, repository_mock).update_word(1, WordUpdate(word="new"), 1)


@pytest.mark.asyncio
async def test_delete_word_returns_deleted_word(entity_factory, async_session, repository_mock):
    async_session.get.return_value = entity_factory(role=UserRole.ADMIN)
    service = build(async_session, repository_mock, delete=AsyncMock(return_value=entity_factory(id=8)))
    assert (await service.delete_word(8, 1)).id == 8
    async_session.commit.assert_awaited_once()
