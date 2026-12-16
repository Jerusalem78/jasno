from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.security import get_current_user
from core.database import get_db
from courses.schemas import CourseCreate, CourseRead, CourseUpdate
from courses.service import CourseService
from users.models import UserOrm

course_router = APIRouter(prefix="/courses", tags=["courses"])


def get_course_service(session: AsyncSession = Depends(get_db)) -> CourseService:
    return CourseService(session)


@course_router.get("", response_model=list[CourseRead])
async def get_courses(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: CourseService = Depends(get_course_service),
) -> list[CourseRead]:
    return await service.get_courses(offset=offset, limit=limit)


@course_router.get("/me", response_model=list[CourseRead])
async def get_my_courses(
    current_user: UserOrm = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> list[CourseRead]:
    return await service.get_my_courses(current_user.id)


@course_router.post("/{course_id}/enroll", response_model=CourseRead)
async def enroll_in_course(
    course_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> CourseRead:
    return await service.enroll_user(course_id, current_user.id)


@course_router.delete("/{course_id}/enroll", status_code=204)
async def leave_course(
    course_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> Response:
    await service.unenroll_user(course_id, current_user.id)
    return Response(status_code=204)


@course_router.get("/{course_id}", response_model=CourseRead)
async def get_course(
    course_id: int,
    service: CourseService = Depends(get_course_service),
) -> CourseRead:
    return await service.get_course(course_id)


@course_router.post("", response_model=CourseRead)
async def create_course(
    data: CourseCreate,
    current_user: UserOrm = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> CourseRead:
    return await service.create_course(data, current_user.id)


@course_router.patch("/{course_id}", response_model=CourseRead)
async def update_course(
    course_id: int,
    data: CourseUpdate,
    current_user: UserOrm = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> CourseRead:
    return await service.update_course(course_id, data, current_user.id)


@course_router.delete("/{course_id}", response_model=CourseRead)
async def delete_course(
    course_id: int,
    current_user: UserOrm = Depends(get_current_user),
    service: CourseService = Depends(get_course_service),
) -> CourseRead:
    return await service.delete_course(course_id, current_user.id)
