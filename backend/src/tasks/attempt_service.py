from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import LessonProgressStatus
from core.exceptions import TaskNotFoundException
from core.pagination import DEFAULT_PAGE_SIZE
from lessons.models import UserLessonProgressOrm
from tasks.attempt_repository import TaskAttemptRepository
from tasks.models import TaskOrm, UserTaskAttemptOrm
from tasks.schemas import TaskAttemptCreate, TaskAttemptRead


class TaskAttemptService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = TaskAttemptRepository(session)

    async def submit_attempt(
        self,
        user_id: int,
        task_id: int,
        data: TaskAttemptCreate,
    ) -> TaskAttemptRead:
        task = await self.session.get(TaskOrm, task_id)
        if task is None:
            raise TaskNotFoundException()

        is_correct = data.user_answer == task.correct_answer
        attempt = await self.repository.create(
            user_id=user_id,
            task_id=task_id,
            user_answer=data.user_answer,
            is_correct=is_correct,
        )
        await self._update_lesson_progress(user_id, task, is_correct)
        await self.session.commit()
        return TaskAttemptRead.model_validate(attempt)

    async def get_my_attempts(
        self,
        user_id: int,
        task_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[TaskAttemptRead]:
        if await self.session.get(TaskOrm, task_id) is None:
            raise TaskNotFoundException()
        attempts = await self.repository.get_for_user_and_task(
            user_id=user_id,
            task_id=task_id,
            offset=offset,
            limit=limit,
        )
        return [TaskAttemptRead.model_validate(attempt) for attempt in attempts]

    async def _update_lesson_progress(
        self,
        user_id: int,
        task: TaskOrm,
        is_correct: bool,
    ) -> None:
        now = datetime.now(UTC)
        progress = await self.session.get(
            UserLessonProgressOrm,
            (user_id, task.lesson_id),
        )
        if progress is None:
            progress = UserLessonProgressOrm(
                user_id=user_id,
                lesson_id=task.lesson_id,
                status=LessonProgressStatus.IN_PROGRESS,
                started_at=now,
            )
            self.session.add(progress)
        elif progress.status != LessonProgressStatus.COMPLETED:
            progress.status = LessonProgressStatus.IN_PROGRESS
            if progress.started_at is None:
                progress.started_at = now

        if not is_correct or progress.status == LessonProgressStatus.COMPLETED:
            return

        correct_attempt_exists = (
            select(UserTaskAttemptOrm.id)
            .where(
                UserTaskAttemptOrm.user_id == user_id,
                UserTaskAttemptOrm.task_id == TaskOrm.id,
                UserTaskAttemptOrm.is_correct.is_(True),
            )
            .exists()
        )
        incomplete_task = await self.session.scalar(
            select(TaskOrm.id)
            .where(
                TaskOrm.lesson_id == task.lesson_id,
                ~correct_attempt_exists,
            )
            .limit(1)
        )
        if incomplete_task is None:
            progress.status = LessonProgressStatus.COMPLETED
            progress.completed_at = now
