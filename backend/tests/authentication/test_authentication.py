from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

import pytest

from authentication.schemas import LoginRequest
from authentication.service import AuthenticationService
from core.enums import UserRole
from core.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from users.schemas import UserCreate


def build(session, repository_mock, **methods):
    service = AuthenticationService(session)
    service.repository = repository_mock(**methods)
    return service


@pytest.mark.asyncio
async def test_register_creates_lowercase_student(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, create=AsyncMock(return_value=entity_factory(email="user@example.com")))
    data = UserCreate(email="User@Example.com", name="Alice", password="password123")
    with patch("authentication.service.hash_password", return_value="hashed"):
        result = await service.register(data)
    assert result.email == "user@example.com"
    assert service.repository.create.await_args.kwargs["role"] == UserRole.STUDENT
    async_session.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_register_hashes_password(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, create=AsyncMock(return_value=entity_factory()))
    with patch("authentication.service.hash_password", return_value="encoded") as hash_password:
        await service.register(UserCreate(email="u@example.com", name="Alice", password="password123"))
    hash_password.assert_called_once_with("password123")
    assert service.repository.create.await_args.kwargs["password_hash"] == "encoded"


@pytest.mark.asyncio
async def test_register_rejects_duplicate_email(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_email=AsyncMock(return_value=entity_factory()))
    with pytest.raises(UserAlreadyExistsException):
        await service.register(UserCreate(email="u@example.com", name="Alice", password="password123"))
    service.repository.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_login_returns_bearer_token(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_email=AsyncMock(return_value=entity_factory(id=8)))
    with patch("authentication.service.verify_password", return_value=True), patch("authentication.service.create_access_token", return_value="jwt"):
        result = await service.login(LoginRequest(email="u@example.com", password="password"))
    assert result.access_token == "jwt" and result.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_rejects_unknown_user(async_session, repository_mock):
    with patch("authentication.service.verify_password", return_value=True):
        with pytest.raises(InvalidCredentialsException):
            await build(async_session, repository_mock).login(LoginRequest(email="u@example.com", password="password"))


@pytest.mark.asyncio
async def test_login_rejects_wrong_password(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_email=AsyncMock(return_value=entity_factory()))
    with patch("authentication.service.verify_password", return_value=False):
        with pytest.raises(InvalidCredentialsException):
            await service.login(LoginRequest(email="u@example.com", password="wrong"))


@pytest.mark.asyncio
async def test_login_rejects_inactive_user(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock, get_by_email=AsyncMock(return_value=entity_factory(is_active=False)))
    with patch("authentication.service.verify_password", return_value=True):
        with pytest.raises(InvalidCredentialsException):
            await service.login(LoginRequest(email="u@example.com", password="password"))


@pytest.mark.asyncio
async def test_google_login_requires_configured_client(entity_factory, async_session, repository_mock):
    service = build(async_session, repository_mock)
    with patch("authentication.service.setting.GOOGLE_CLIENT_ID", ""):
        with pytest.raises(InvalidCredentialsException):
            await service.login_with_google("credential")


@pytest.mark.asyncio
async def test_google_login_rejects_unverified_email(async_session, repository_mock):
    service = build(async_session, repository_mock)
    with patch("authentication.service.setting.GOOGLE_CLIENT_ID", "client"), patch(
        "authentication.service.id_token.verify_oauth2_token", return_value={"email": "u@example.com", "email_verified": False}
    ):
        with pytest.raises(InvalidCredentialsException):
            await service.login_with_google("credential")


@pytest.mark.asyncio
async def test_logout_revokes_token_and_commits(async_session, repository_mock):
    expires = datetime.now(UTC)
    await build(async_session, repository_mock).logout("jti-value", expires)
    assert len(async_session.added) == 1
    assert async_session.added[0].jti == "jti-value"
    assert async_session.added[0].expires_at == expires
    async_session.commit.assert_awaited_once()
