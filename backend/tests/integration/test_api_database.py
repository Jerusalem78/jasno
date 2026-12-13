import pytest
from sqlalchemy import select

from core.enums import LessonProgressStatus, UserRole, WordLearningStatus
from users.models import UserOrm


async def register(client, email="student@integration.test"):
    response = await client.post(
        "/auth/register",
        json={"email": email, "name": "Integration Student", "password": "student-password"},
    )
    assert response.status_code == 201, response.text
    return response.json()


async def login(client, email="student@integration.test", password="student-password"):
    response = await client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


async def create_course(client, token):
    response = await client.post(
        "/courses",
        headers=auth(token),
        json={"title": "Integration English", "description": "Course for integration tests", "language": "en", "level": "A1"},
    )
    assert response.status_code == 200, response.text
    return response.json()


async def create_lesson(client, token, course_id):
    response = await client.post(
        "/lessons",
        headers=auth(token),
        json={"course_id": course_id, "title": "First lesson", "description": "Lesson body", "position": 1},
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.asyncio
async def test_registration_login_and_profile_use_database(integration_context, integration_client):
    user = await register(integration_client)
    assert "password" not in user and "password_hash" not in user

    token = await login(integration_client)
    profile = await integration_client.get("/users/me", headers=auth(token))
    assert profile.status_code == 200
    assert profile.json()["email"] == "student@integration.test"

    async with integration_context() as session:
        stored_user = await session.scalar(select(UserOrm).where(UserOrm.id == user["id"]))
        assert stored_user is not None
        assert stored_user.password_hash != "student-password"
        assert stored_user.role == UserRole.STUDENT


@pytest.mark.asyncio
async def test_duplicate_registration_and_bad_password_return_errors(integration_context, integration_client):
    await register(integration_client)
    duplicate = await integration_client.post(
        "/auth/register",
        json={"email": "student@integration.test", "name": "Duplicate", "password": "student-password"},
    )
    wrong_password = await integration_client.post(
        "/auth/login",
        json={"email": "student@integration.test", "password": "incorrect-password"},
    )
    assert duplicate.status_code == 409
    assert wrong_password.status_code == 401


@pytest.mark.asyncio
async def test_profile_patch_persists_to_database(integration_context, integration_client):
    await register(integration_client)
    token = await login(integration_client)
    response = await integration_client.patch(
        "/users/me",
        headers=auth(token),
        json={"name": "Updated Student", "daily_goal_minutes": 25},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Student"
    assert response.json()["daily_goal_minutes"] == 25

    async with integration_context() as session:
        stored = await session.scalar(select(UserOrm).where(UserOrm.email == "student@integration.test"))
        assert stored.name == "Updated Student" and stored.daily_goal_minutes == 25


@pytest.mark.asyncio
async def test_course_create_update_and_delete_round_trip(integration_context, integration_client):
    await register(integration_client)
    token = await login(integration_client)
    course = await create_course(integration_client, token)

    updated = await integration_client.patch(
        f"/courses/{course['id']}", headers=auth(token), json={"title": "Updated course"}
    )
    listed = await integration_client.get("/courses")
    deleted = await integration_client.delete(f"/courses/{course['id']}", headers=auth(token))
    assert updated.status_code == 200 and updated.json()["title"] == "Updated course"
    assert listed.status_code == 200 and listed.json()[0]["id"] == course["id"]
    assert deleted.status_code == 200


@pytest.mark.asyncio
async def test_lesson_routes_persist_lesson_and_progress(integration_context, integration_client):
    await register(integration_client)
    token = await login(integration_client)
    course = await create_course(integration_client, token)
    lesson = await create_lesson(integration_client, token, course["id"])

    started = await integration_client.post(f"/lessons/{lesson['id']}/progress/start", headers=auth(token))
    progress = await integration_client.get(f"/lessons/{lesson['id']}/progress", headers=auth(token))
    assert started.status_code == 200 and started.json()["status"] == LessonProgressStatus.IN_PROGRESS.value
    assert progress.status_code == 200 and progress.json()["lesson_id"] == lesson["id"]


@pytest.mark.asyncio
async def test_task_attempts_update_lesson_progress_in_database(integration_context, integration_client):
    await register(integration_client)
    token = await login(integration_client)
    course = await create_course(integration_client, token)
    lesson = await create_lesson(integration_client, token, course["id"])
    task_response = await integration_client.post(
        f"/lessons/{lesson['id']}/tasks",
        headers=auth(token),
        json={
            "type": "multiple_choice",
            "question": "Choose the translation",
            "content": {"options": ["hello", "bye"]},
            "correct_answer": {"answer": "hello"},
            "position": 1,
        },
    )
    assert task_response.status_code == 200, task_response.text
    task_id = task_response.json()["id"]

    wrong = await integration_client.post(
        f"/tasks/{task_id}/attempts", headers=auth(token), json={"user_answer": {"answer": "bye"}}
    )
    correct = await integration_client.post(
        f"/tasks/{task_id}/attempts", headers=auth(token), json={"user_answer": {"answer": "hello"}}
    )
    progress = await integration_client.get(f"/lessons/{lesson['id']}/progress", headers=auth(token))
    attempts = await integration_client.get(f"/tasks/{task_id}/attempts/me", headers=auth(token))
    assert wrong.status_code == 200 and wrong.json()["is_correct"] is False
    assert correct.status_code == 200 and correct.json()["is_correct"] is True
    assert progress.json()["status"] == LessonProgressStatus.COMPLETED.value
    assert len(attempts.json()) == 2


@pytest.mark.asyncio
async def test_admin_word_creation_and_student_word_progress(integration_context, integration_client, seeded_admin):
    admin_token = await login(integration_client, "admin@integration.test", "admin-password")
    created = await integration_client.post(
        "/words",
        headers=auth(admin_token),
        json={"word": "hello", "translation": "привет", "part_of_speech": "noun"},
    )
    assert created.status_code == 200, created.text
    word_id = created.json()["id"]

    await register(integration_client)
    student_token = await login(integration_client)
    saved = await integration_client.post(f"/words/{word_id}/save", headers=auth(student_token))
    answer = await integration_client.post(
        f"/words/{word_id}/answer", headers=auth(student_token), json={"is_correct": True}
    )
    assert saved.status_code == 200
    assert answer.status_code == 200
    assert answer.json()["status"] == WordLearningStatus.LEARNING.value
    my_words = await integration_client.get("/words/me", headers=auth(student_token))
    assert my_words.status_code == 200 and my_words.json()[0]["word"]["id"] == word_id


@pytest.mark.asyncio
async def test_student_cannot_create_global_word(integration_context, integration_client):
    await register(integration_client)
    token = await login(integration_client)
    response = await integration_client.post(
        "/words", headers=auth(token), json={"word": "hello", "translation": "привет"}
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_logout_revokes_token_and_validation_rejects_bad_query(integration_context, integration_client):
    await register(integration_client)
    token = await login(integration_client)
    logout = await integration_client.post("/auth/logout", headers=auth(token))
    profile = await integration_client.get("/users/me", headers=auth(token))
    invalid_query = await integration_client.get("/courses?limit=101")
    assert logout.status_code == 204
    assert profile.status_code == 401
    assert invalid_query.status_code == 422
