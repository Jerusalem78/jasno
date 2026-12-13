from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

from authentication.route import get_authentication_service
from courses.route import get_course_service
from lessons.route import get_lesson_progress_service
from tasks.route import get_task_attempt_service, get_task_service
from users.route import get_user_service
from words.route import get_word_service


def now_text():
    return datetime.now(UTC).isoformat()


def user_payload():
    return {
        "id": 7,
        "email": "user@example.com",
        "name": "Test User",
        "native_language": "ru",
        "daily_goal_minutes": 15,
        "is_active": True,
        "created_at": now_text(),
        "updated_at": now_text(),
        "email_verified_at": None,
    }


def course_payload():
    return {
        "id": 1,
        "title": "English A1",
        "description": "Introductory course",
        "language": "en",
        "level": "A1",
        "is_published": False,
        "created_by_id": 7,
        "created_at": now_text(),
        "updated_at": now_text(),
    }


def dependency_provider(service):
    async def provide():
        return service

    return provide


def test_login_route_returns_token(http_client, api_app):
    calls = []

    async def login(data):
        calls.append(data)
        return {"access_token": "jwt", "token_type": "bearer"}

    service = SimpleNamespace(login=login)
    api_app.dependency_overrides[get_authentication_service] = dependency_provider(service)
    response = http_client.post("/auth/login", json={"email": "user@example.com", "password": "password"})
    assert response.status_code == 200
    assert response.json() == {"access_token": "jwt", "token_type": "bearer"}
    assert len(calls) == 1 and calls[0].email == "user@example.com"


def test_user_profile_route_returns_profile(http_client, api_app):
    service = SimpleNamespace(get_user=AsyncMock(return_value=user_payload()))
    api_app.dependency_overrides[get_user_service] = dependency_provider(service)
    response = http_client.get("/users/me")
    assert response.status_code == 200
    assert response.json()["id"] == 7
    service.get_user.assert_awaited_once_with(user_id=7)


def test_courses_list_route_returns_json_list(http_client, api_app):
    service = SimpleNamespace(get_courses=AsyncMock(return_value=[course_payload()]))
    api_app.dependency_overrides[get_course_service] = dependency_provider(service)
    response = http_client.get("/courses?offset=2&limit=5")
    assert response.status_code == 200
    assert response.json()[0]["title"] == "English A1"
    service.get_courses.assert_awaited_once_with(offset=2, limit=5)


def test_course_details_route_returns_item(http_client, api_app):
    service = SimpleNamespace(get_course=AsyncMock(return_value=course_payload()))
    api_app.dependency_overrides[get_course_service] = dependency_provider(service)
    response = http_client.get("/courses/1")
    assert response.status_code == 200 and response.json()["id"] == 1
    service.get_course.assert_awaited_once_with(1)


def test_course_create_route_passes_body_and_user_id(http_client, api_app):
    service = SimpleNamespace(create_course=AsyncMock(return_value=course_payload()))
    api_app.dependency_overrides[get_course_service] = dependency_provider(service)
    body = {"title": "English A1", "description": "Introductory course", "language": "en", "level": "A1"}
    response = http_client.post("/courses", json=body)
    assert response.status_code == 200 and response.json()["id"] == 1
    service.create_course.assert_awaited_once()
    assert service.create_course.await_args.args[1] == 7


def test_course_list_rejects_limit_over_maximum(http_client, api_app):
    api_app.dependency_overrides[get_course_service] = dependency_provider(SimpleNamespace())
    response = http_client.get("/courses?limit=101")
    assert response.status_code == 422


def test_lesson_progress_route_returns_progress(http_client, api_app):
    progress = {"lesson_id": 3, "status": "in_progress", "started_at": now_text(), "completed_at": None}
    service = SimpleNamespace(get_lesson_progress=AsyncMock(return_value=progress))
    api_app.dependency_overrides[get_lesson_progress_service] = dependency_provider(service)
    response = http_client.get("/lessons/3/progress")
    assert response.status_code == 200 and response.json()["status"] == "in_progress"
    service.get_lesson_progress.assert_awaited_once_with(7, 3)


def test_task_details_route_returns_task(http_client, api_app):
    task = {"id": 2, "lesson_id": 3, "type": "multiple_choice", "question": "Pick one", "content": {"options": ["a"]}, "position": 1, "created_at": now_text(), "updated_at": now_text()}
    service = SimpleNamespace(get_task=AsyncMock(return_value=task))
    api_app.dependency_overrides[get_task_service] = dependency_provider(service)
    response = http_client.get("/tasks/2")
    assert response.status_code == 200 and response.json()["question"] == "Pick one"
    service.get_task.assert_awaited_once_with(task_id=2)


def test_submit_attempt_route_returns_attempt(http_client, api_app):
    attempt = {"id": 4, "task_id": 2, "user_answer": {"answer": "a"}, "is_correct": True, "created_at": now_text()}
    service = SimpleNamespace(submit_attempt=AsyncMock(return_value=attempt))
    api_app.dependency_overrides[get_task_attempt_service] = dependency_provider(service)
    response = http_client.post("/tasks/2/attempts", json={"user_answer": {"answer": "a"}})
    assert response.status_code == 200 and response.json()["is_correct"] is True
    assert service.submit_attempt.await_args.args[0:2] == (7, 2)


def test_word_details_route_returns_word(http_client, api_app):
    word = {"id": 5, "word": "hello", "translation": "привет", "transcription": None, "part_of_speech": "noun", "example": None, "example_translation": None, "created_at": now_text(), "updated_at": now_text()}
    service = SimpleNamespace(get_word=AsyncMock(return_value=word))
    api_app.dependency_overrides[get_word_service] = dependency_provider(service)
    response = http_client.get("/words/5")
    assert response.status_code == 200 and response.json()["translation"] == "привет"
    service.get_word.assert_awaited_once_with(5)
