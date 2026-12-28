from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import LessonProgressStatus
from core.exceptions import LessonNotFoundException
from core.pagination import DEFAULT_PAGE_SIZE
from lessons.models import LessonOrm, UserLessonProgressOrm
from lessons.progress_repository import LessonProgressRepository
from lessons.progress_schemas import LessonProgressRead


class LessonProgressService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = LessonProgressRepository(session)

    async def get_my_progress(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = DEFAULT_PAGE_SIZE,
    ) -> list[LessonProgressRead]:
        progresses = await self.repository.get_for_user(user_id, offset, limit)
        return [LessonProgressRead.model_validate(item) for item in progresses]

    async def get_lesson_progress(
        self,
        user_id: int,
        lesson_id: int,
    ) -> LessonProgressRead:
        await self._get_lesson(lesson_id)
        progress = await self.repository.get_by_user_and_lesson(user_id, lesson_id)
        if progress is None:
            return LessonProgressRead(
                lesson_id=lesson_id,
                status=LessonProgressStatus.NOT_STARTED,
            )
        return LessonProgressRead.model_validate(progress)

    async def start_lesson(self, user_id: int, lesson_id: int) -> LessonProgressRead:
        await self._get_lesson(lesson_id)
        progress = await self.repository.get_by_user_and_lesson(user_id, lesson_id)
        now = datetime.now(UTC)

        if progress is None:
            progress = UserLessonProgressOrm(
                user_id=user_id,
                lesson_id=lesson_id,
                status=LessonProgressStatus.IN_PROGRESS,
                started_at=now,
            )
            self.session.add(progress)
        elif progress.status != LessonProgressStatus.COMPLETED:
            progress.status = LessonProgressStatus.IN_PROGRESS
            if progress.started_at is None:
                progress.started_at = now
        else:
            return LessonProgressRead.model_validate(progress)

        await self.session.commit()
        return LessonProgressRead.model_validate(progress)

    async def complete_lesson(self, user_id: int, lesson_id: int) -> LessonProgressRead:
        await self._get_lesson(lesson_id)
        progress = await self.repository.get_by_user_and_lesson(user_id, lesson_id)
        now = datetime.now(UTC)

        if progress is None:
            progress = UserLessonProgressOrm(
                user_id=user_id,
                lesson_id=lesson_id,
                status=LessonProgressStatus.COMPLETED,
                started_at=now,
                completed_at=now,
            )
            self.session.add(progress)
        else:
            if progress.started_at is None:
                progress.started_at = now
            if progress.status != LessonProgressStatus.COMPLETED:
                progress.status = LessonProgressStatus.COMPLETED
                progress.completed_at = now

        await self.session.commit()
        return LessonProgressRead.model_validate(progress)

    async def _get_lesson(self, lesson_id: int) -> LessonOrm:
        lesson = await self.session.get(LessonOrm, lesson_id)
        if lesson is None:
            raise LessonNotFoundException()
        return lesson
