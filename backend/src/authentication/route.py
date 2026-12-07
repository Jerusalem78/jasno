from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.schemas import LoginRequest, TokenRead
from authentication.service import AuthenticationService
from core.database import get_db
from users.schemas import UserCreate, UserRead


auth_router = APIRouter(prefix="/auth", tags=["authentication"])


def get_authentication_service(
    session: AsyncSession = Depends(get_db),
) -> AuthenticationService:
    return AuthenticationService(session)


@auth_router.post("/register", response_model=UserRead, status_code=201)
async def register(
    data: UserCreate,
    service: AuthenticationService = Depends(get_authentication_service),
) -> UserRead:
    return await service.register(data)


@auth_router.post("/login", response_model=TokenRead)
async def login(
    data: LoginRequest,
    service: AuthenticationService = Depends(get_authentication_service),
) -> TokenRead:
    return await service.login(data)
