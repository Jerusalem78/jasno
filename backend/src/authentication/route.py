from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.schemas import GoogleLoginRequest, LoginRequest, TokenRead
from authentication.security import get_access_token_payload, get_current_user
from authentication.service import AuthenticationService
from core.database import get_db
from users.schemas import UserCreate, UserRead
from users.models import UserOrm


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


@auth_router.post("/google", response_model=TokenRead)
async def login_with_google(
    data: GoogleLoginRequest,
    service: AuthenticationService = Depends(get_authentication_service),
) -> TokenRead:
    return await service.login_with_google(data.credential)


@auth_router.post("/logout", status_code=204)
async def logout(
    payload: dict = Depends(get_access_token_payload),
    current_user: UserOrm = Depends(get_current_user),
    service: AuthenticationService = Depends(get_authentication_service),
) -> Response:
    expires_at = datetime.fromtimestamp(float(payload["exp"]), UTC)
    await service.logout(jti=payload["jti"], expires_at=expires_at)
    return Response(status_code=204)
