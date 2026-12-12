from hashlib import sha256
from typing import ClassVar

from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy import select
from starlette.requests import Request

from authentication.models import RevokedTokenOrm
from authentication.security import verify_password
from core.database import async_session_maker, engine
from core.enums import UserRole
from core.settings import setting
from courses.models import CourseOrm
from lessons.models import LessonOrm, UserLessonProgressOrm
from tasks.models import TaskOrm, UserTaskAttemptOrm
from users.models import UserCourseOrm, UserOrm
from words.models import LessonWordOrm, UserWordOrm, WordOrm


class AdminAuthentication(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        email = str(form.get("username", "")).strip().lower()
        password = str(form.get("password", ""))

        async with async_session_maker() as session:
            result = await session.scalars(
                select(UserOrm).where(UserOrm.email == email)
            )
            user = result.first()

        if (
            user is None
            or not user.is_active
            or user.role != UserRole.ADMIN
            or not verify_password(password, user.password_hash)
        ):
            return False

        request.session["user_id"] = user.id
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        user_id = request.session.get("user_id")
        if user_id is None:
            return False

        async with async_session_maker() as session:
            user = await session.get(UserOrm, user_id)

        return bool(user and user.is_active and user.role == UserRole.ADMIN)


class UserAdmin(ModelView, model=UserOrm):
    name = "Пользователь"
    name_plural = "Пользователи"
    column_list: ClassVar[list] = [
        UserOrm.id,
        UserOrm.email,
        UserOrm.name,
        UserOrm.role,
        UserOrm.is_active,
        UserOrm.created_at,
    ]
    column_searchable_list: ClassVar[list] = [UserOrm.email, UserOrm.name]
    column_sortable_list: ClassVar[list] = [UserOrm.id, UserOrm.email, UserOrm.created_at]
    column_details_exclude_list: ClassVar[list] = [UserOrm.password_hash]
    form_columns: ClassVar[list] = [
        UserOrm.email,
        UserOrm.name,
        UserOrm.role,
        UserOrm.native_language,
        UserOrm.pfp,
        UserOrm.daily_goal_minutes,
        UserOrm.is_active,
        UserOrm.email_verified_at,
    ]
    can_create = False


class UserCourseAdmin(ModelView, model=UserCourseOrm):
    name = "Запись на курс"
    name_plural = "Записи на курсы"
    column_list: ClassVar[list] = [UserCourseOrm.user_id, UserCourseOrm.course_id]
    column_sortable_list: ClassVar[list] = [UserCourseOrm.user_id, UserCourseOrm.course_id]
    form_include_pk = True
    form_columns: ClassVar[list] = [UserCourseOrm.user_id, UserCourseOrm.course_id]


class RevokedTokenAdmin(ModelView, model=RevokedTokenOrm):
    name = "Отозванный токен"
    name_plural = "Отозванные токены"
    column_list: ClassVar[list] = [RevokedTokenOrm.jti, RevokedTokenOrm.expires_at]
    column_sortable_list: ClassVar[list] = [RevokedTokenOrm.expires_at]
    can_create = False
    can_edit = False
    can_delete = False


class CourseAdmin(ModelView, model=CourseOrm):
    name = "Курс"
    name_plural = "Курсы"
    column_list: ClassVar[list] = [
        CourseOrm.id,
        CourseOrm.title,
        CourseOrm.language,
        CourseOrm.level,
        CourseOrm.is_published,
        CourseOrm.created_by_id,
    ]
    column_searchable_list: ClassVar[list] = [CourseOrm.title]
    column_sortable_list: ClassVar[list] = [CourseOrm.id, CourseOrm.title, CourseOrm.level]
    form_columns: ClassVar[list] = [
        CourseOrm.title,
        CourseOrm.description,
        CourseOrm.language,
        CourseOrm.level,
        CourseOrm.is_published,
        CourseOrm.created_by_id,
    ]


class LessonAdmin(ModelView, model=LessonOrm):
    name = "Урок"
    name_plural = "Уроки"
    column_list: ClassVar[list] = [
        LessonOrm.id,
        LessonOrm.course_id,
        LessonOrm.title,
        LessonOrm.position,
        LessonOrm.created_at,
    ]
    column_searchable_list: ClassVar[list] = [LessonOrm.title]
    column_sortable_list: ClassVar[list] = [LessonOrm.id, LessonOrm.course_id, LessonOrm.position]
    form_columns: ClassVar[list] = [LessonOrm.course_id, LessonOrm.title, LessonOrm.description, LessonOrm.position]


class UserLessonProgressAdmin(ModelView, model=UserLessonProgressOrm):
    name = "Прогресс по уроку"
    name_plural = "Прогресс по урокам"
    column_list: ClassVar[list] = [
        UserLessonProgressOrm.user_id,
        UserLessonProgressOrm.lesson_id,
        UserLessonProgressOrm.status,
        UserLessonProgressOrm.started_at,
        UserLessonProgressOrm.completed_at,
    ]
    column_sortable_list: ClassVar[list] = [
        UserLessonProgressOrm.user_id,
        UserLessonProgressOrm.lesson_id,
        UserLessonProgressOrm.status,
    ]
    form_include_pk = True
    form_columns: ClassVar[list] = [
        UserLessonProgressOrm.user_id,
        UserLessonProgressOrm.lesson_id,
        UserLessonProgressOrm.status,
        UserLessonProgressOrm.started_at,
        UserLessonProgressOrm.completed_at,
    ]


class TaskAdmin(ModelView, model=TaskOrm):
    name = "Задание"
    name_plural = "Задания"
    column_list: ClassVar[list] = [
        TaskOrm.id,
        TaskOrm.lesson_id,
        TaskOrm.type,
        TaskOrm.question,
        TaskOrm.position,
    ]
    column_searchable_list: ClassVar[list] = [TaskOrm.question]
    column_sortable_list: ClassVar[list] = [TaskOrm.id, TaskOrm.lesson_id, TaskOrm.position]
    form_columns: ClassVar[list] = [
        TaskOrm.lesson_id,
        TaskOrm.type,
        TaskOrm.question,
        TaskOrm.content,
        TaskOrm.correct_answer,
        TaskOrm.position,
    ]


class UserTaskAttemptAdmin(ModelView, model=UserTaskAttemptOrm):
    name = "Попытка задания"
    name_plural = "Попытки заданий"
    column_list: ClassVar[list] = [
        UserTaskAttemptOrm.id,
        UserTaskAttemptOrm.user_id,
        UserTaskAttemptOrm.task_id,
        UserTaskAttemptOrm.is_correct,
        UserTaskAttemptOrm.created_at,
    ]
    column_sortable_list: ClassVar[list] = [
        UserTaskAttemptOrm.id,
        UserTaskAttemptOrm.user_id,
        UserTaskAttemptOrm.task_id,
        UserTaskAttemptOrm.created_at,
    ]
    form_columns: ClassVar[list] = [
        UserTaskAttemptOrm.user_id,
        UserTaskAttemptOrm.task_id,
        UserTaskAttemptOrm.user_answer,
        UserTaskAttemptOrm.is_correct,
    ]
    can_edit = False


class WordAdmin(ModelView, model=WordOrm):
    name = "Слово"
    name_plural = "Слова"
    column_list: ClassVar[list] = [
        WordOrm.id,
        WordOrm.word,
        WordOrm.translation,
        WordOrm.transcription,
        WordOrm.part_of_speech,
    ]
    column_searchable_list: ClassVar[list] = [WordOrm.word, WordOrm.translation]
    column_sortable_list: ClassVar[list] = [WordOrm.id, WordOrm.word, WordOrm.translation]
    form_columns: ClassVar[list] = [
        WordOrm.word,
        WordOrm.translation,
        WordOrm.transcription,
        WordOrm.part_of_speech,
        WordOrm.example,
        WordOrm.example_translation,
    ]


class UserWordAdmin(ModelView, model=UserWordOrm):
    name = "Слово пользователя"
    name_plural = "Слова пользователей"
    column_list: ClassVar[list] = [
        UserWordOrm.user_id,
        UserWordOrm.word_id,
        UserWordOrm.status,
        UserWordOrm.correct_streak,
        UserWordOrm.last_reviewed_at,
    ]
    column_sortable_list: ClassVar[list] = [
        UserWordOrm.user_id,
        UserWordOrm.word_id,
        UserWordOrm.status,
    ]
    form_include_pk = True
    form_columns: ClassVar[list] = [
        UserWordOrm.user_id,
        UserWordOrm.word_id,
        UserWordOrm.status,
        UserWordOrm.correct_streak,
        UserWordOrm.last_reviewed_at,
    ]


class LessonWordAdmin(ModelView, model=LessonWordOrm):
    name = "Слово урока"
    name_plural = "Слова уроков"
    column_list: ClassVar[list] = [
        LessonWordOrm.lesson_id,
        LessonWordOrm.word_id,
        LessonWordOrm.position,
    ]
    column_sortable_list: ClassVar[list] = [
        LessonWordOrm.lesson_id,
        LessonWordOrm.word_id,
        LessonWordOrm.position,
    ]
    form_include_pk = True
    form_columns: ClassVar[list] = [
        LessonWordOrm.lesson_id,
        LessonWordOrm.word_id,
        LessonWordOrm.position,
    ]


def setup_admin(app) -> Admin:
    session_secret = sha256(f"{setting.SECRET_KEY}:sqladmin-session".encode()).hexdigest()
    admin = Admin(
        app,
        engine,
        title="Ясно",
        authentication_backend=AdminAuthentication(
            secret_key=session_secret,
            https_only=not setting.DEBUG,
            same_site="lax",
        ),
    )
    for model_view in (
        UserAdmin,
        UserCourseAdmin,
        CourseAdmin,
        LessonAdmin,
        UserLessonProgressAdmin,
        TaskAdmin,
        UserTaskAttemptAdmin,
        WordAdmin,
        UserWordAdmin,
        LessonWordAdmin,
        RevokedTokenAdmin,
    ):
        admin.add_view(model_view)
    return admin
