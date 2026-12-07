from fastapi import APIRouter, Depends
from users.service import UserService
from users.schemas import UserRead, UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from authentication.security import get_current_user
from users.models import UserOrm

user_router = APIRouter(prefix='/users',tags=["users"])

def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(session)

@user_router.get('/me', response_model=UserRead)
async def get_my_profile(
    user: UserOrm = Depends(get_current_user),
    service : UserService = Depends(get_user_service)
    ) -> UserRead:
    return await service.get_user(user_id=user.id)

@user_router.patch('/me', response_model=UserRead)
async def patch_my_profile(
    data: UserUpdate,
    user: UserOrm = Depends(get_current_user),
    service : UserService = Depends(get_user_service)
    ) -> UserRead:
    return await service.update_user(user_id=user.id, data=data)

@user_router.delete('/me')
async def delete_my_profile(
    user: UserOrm = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    return await service.delete_user(user_id=user.id)
