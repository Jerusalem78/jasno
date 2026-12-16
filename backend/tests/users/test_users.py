import pytest
from unittest.mock import AsyncMock

from core.exceptions import UserNotFoundException
from users.schemas import UserUpdate
from users.service import UserService


def service_with_repo(async_session, repository_mock):
    service = UserService(async_session)
    service.repository = repository_mock()
    return service


@pytest.mark.asyncio
async def test_get_user_returns_user_read(entity_factory, async_session, repository_mock):
    repo = repository_mock(get_by_id=AsyncMock(return_value=entity_factory(id=4)))
    service = UserService(async_session)
    service.repository = repo
    result = await service.get_user(4)
    assert result.id == 4 and result.email == "user@example.com"


@pytest.mark.asyncio
async def test_get_user_missing_raises(entity_factory, async_session, repository_mock):
    service = service_with_repo(async_session, repository_mock)
    with pytest.raises(UserNotFoundException):
        await service.get_user(99)


@pytest.mark.asyncio
async def test_get_users_returns_validated_list(entity_factory, async_session, repository_mock):
    service = UserService(async_session)
    service.repository = repository_mock(get_all=AsyncMock(return_value=[entity_factory(id=1), entity_factory(id=2)]))
    result = await service.get_users()
    assert [user.id for user in result] == [1, 2]


@pytest.mark.asyncio
async def test_get_users_passes_pagination(async_session, repository_mock):
    repo = repository_mock(get_all=AsyncMock(return_value=[]))
    service = UserService(async_session)
    service.repository = repo
    assert await service.get_users(offset=3, limit=7) == []
    repo.get_all.assert_awaited_once_with(offset=3, limit=7)


@pytest.mark.asyncio
async def test_update_user_returns_updated_data(entity_factory, async_session, repository_mock):
    repo = repository_mock(update=AsyncMock(return_value=entity_factory(name="New name")))
    service = UserService(async_session)
    service.repository = repo
    result = await service.update_user(1, UserUpdate(name="New name"))
    assert result.name == "New name"
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_update_user_sends_only_set_fields(entity_factory, async_session, repository_mock):
    repo = repository_mock(update=AsyncMock(return_value=entity_factory(name="New name")))
    service = UserService(async_session)
    service.repository = repo
    await service.update_user(1, UserUpdate(name="New name", native_language=None))
    repo.update.assert_awaited_once_with(1, name="New name")


@pytest.mark.asyncio
async def test_update_user_missing_raises(entity_factory, async_session, repository_mock):
    service = UserService(async_session)
    service.repository = repository_mock(update=AsyncMock(return_value=None))
    with pytest.raises(UserNotFoundException):
        await service.update_user(1, UserUpdate(name="New name"))


@pytest.mark.asyncio
async def test_empty_update_returns_current_user(entity_factory, async_session, repository_mock):
    service = UserService(async_session)
    service.repository = repository_mock(get_by_id=AsyncMock(return_value=entity_factory()))
    result = await service.update_user(1, UserUpdate())
    assert result.id == 1
    service.repository.update.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_user_returns_deleted_user(entity_factory, async_session, repository_mock):
    from unittest.mock import AsyncMock
    service = UserService(async_session)
    service.repository = repository_mock(delete=AsyncMock(return_value=entity_factory(id=6)))
    result = await service.delete_user(6)
    assert result.id == 6
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_delete_user_missing_raises(async_session, repository_mock):
    service = service_with_repo(async_session, repository_mock)
    with pytest.raises(UserNotFoundException):
        await service.delete_user(6)
