import sys
import os
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
os.environ.setdefault("DATABASE_NAME", "test_db")
os.environ.setdefault("DATABASE_USERNAME", "test_user")
os.environ.setdefault("DATABASE_PASSWORD", "test_password")
os.environ.setdefault("DATABASE_HOST", "localhost")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-unit-tests")

from core.enums import LangEnum, LevelEnum, PartOfSpeechEnum, TaskType, UserRole


@pytest.fixture
def now():
    return datetime.now(UTC)


@pytest.fixture
def entity_factory(now):
    def make(**values):
        defaults = {
            "id": 1,
            "created_at": now,
            "updated_at": now,
            "email": "user@example.com",
            "name": "Test User",
            "is_active": True,
            "email_verified_at": None,
            "password_hash": "hashed-password",
            "title": "Test title",
            "description": "Test description",
            "language": LangEnum.EN,
            "level": LevelEnum.A1,
            "is_published": False,
            "created_by_id": 1,
            "course_id": 1,
            "lesson_id": 1,
            "position": 1,
            "question": "Choose an answer",
            "content": {"options": ["a", "b"]},
            "correct_answer": {"answer": "a"},
            "word": "hello",
            "translation": "привет",
            "transcription": None,
            "part_of_speech": None,
            "example": None,
            "example_translation": None,
            "status": None,
            "role": UserRole.STUDENT,
            "native_language": LangEnum.RU,
            "daily_goal_minutes": 15,
            "type": TaskType.MULTIPLE_CHOICE,
            "user_answer": {"answer": "a"},
            "is_correct": True,
            "started_at": None,
            "completed_at": None,
            "correct_streak": 0,
            "last_reviewed_at": None,
            "word_id": 1,
            "user_id": 1,
            "task_id": 1,
            "jti": "token-id",
            "expires_at": now,
        }
        defaults.update(values)
        if defaults["part_of_speech"] is None:
            defaults["part_of_speech"] = PartOfSpeechEnum.NOUN
        return SimpleNamespace(**defaults)

    return make


@pytest.fixture
def async_session():
    session = SimpleNamespace(
        commit=AsyncMock(),
        add=SimpleNamespace(),
        delete=AsyncMock(),
        get=AsyncMock(return_value=None),
        scalar=AsyncMock(),
        scalars=AsyncMock(),
        execute=AsyncMock(),
    )
    added = []
    session.add = added.append
    session.added = added
    return session


@pytest.fixture
def repository_mock():
    def make(**methods):
        defaults = {
            "get_by_id": AsyncMock(return_value=None),
            "get_all": AsyncMock(return_value=[]),
            "create": AsyncMock(return_value=None),
            "update": AsyncMock(return_value=None),
            "delete": AsyncMock(return_value=None),
            "get_by_email": AsyncMock(return_value=None),
            "get_by_user_and_lesson": AsyncMock(return_value=None),
            "get_for_user": AsyncMock(return_value=[]),
            "get_for_user_and_task": AsyncMock(return_value=[]),
            "get_by_user_and_word": AsyncMock(return_value=None),
            "get_for_lesson": AsyncMock(return_value=[]),
            "get_by_lesson_and_word": AsyncMock(return_value=None),
            "get_by_lesson_id": AsyncMock(return_value=[]),
        }
        defaults.update(methods)
        return SimpleNamespace(**defaults)

    return make


@pytest.fixture
def api_app():
    from fastapi import FastAPI

    from authentication.route import auth_router
    from authentication.security import get_access_token_payload, get_current_user
    from courses.route import course_router
    from lessons.route import lesson_router
    from tasks.route import task_router
    from users.route import user_router
    from words.route import word_router

    app = FastAPI()
    for router in (auth_router, user_router, course_router, lesson_router, task_router, word_router):
        app.include_router(router)

    async def current_user():
        return SimpleNamespace(id=7)

    async def token_payload():
        return {"sub": "7", "jti": "test-jti", "exp": 2_000_000_000}

    app.dependency_overrides[get_current_user] = current_user
    app.dependency_overrides[get_access_token_payload] = token_payload
    return app


@pytest.fixture
def http_client(api_app):
    import asyncio
    import httpx

    class SyncASGIClient:
        def request(self, method, url, **kwargs):
            async def send():
                async with httpx.AsyncClient(
                    transport=httpx.ASGITransport(app=api_app),
                    base_url="http://test",
                ) as client:
                    return await client.request(method, url, **kwargs)

            return asyncio.run(send())

        def get(self, url, **kwargs):
            return self.request("GET", url, **kwargs)

        def post(self, url, **kwargs):
            return self.request("POST", url, **kwargs)

    return SyncASGIClient()
