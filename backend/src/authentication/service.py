import secrets
from datetime import UTC, datetime

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from authentication.models import RevokedTokenOrm
from authentication.schemas import LoginRequest, TokenRead
from authentication.security import create_access_token, hash_password, verify_password
from core.enums import UserRole
from core.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from core.settings import setting
from users.models import UserOrm
from users.repository import UserRepository
from users.schemas import UserCreate, UserRead


class AuthenticationService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = UserRepository(UserOrm, session)

    async def register(self, data: UserCreate) -> UserRead:
        if await self.repository.get_by_email(data.email):
            raise UserAlreadyExistsException()

        user_data = data.model_dump(exclude={"password"})
        user_data["email"] = str(data.email).lower()
        user = await self.repository.create(
            **user_data,
            password_hash=hash_password(data.password),
            role=UserRole.STUDENT,
        )
        await self.session.commit()
        return UserRead.model_validate(user)

    async def login(self, data: LoginRequest) -> TokenRead:
        user = await self.repository.get_by_email(data.email)
        if user is None or not verify_password(data.password, user.password_hash):
            raise InvalidCredentialsException()
        if not user.is_active:
            raise InvalidCredentialsException()

        return TokenRead(access_token=create_access_token(user.id))

    async def login_with_google(self, credential: str) -> TokenRead:
        if not setting.GOOGLE_CLIENT_ID:
            raise InvalidCredentialsException()
        try:
            identity = id_token.verify_oauth2_token(
                credential, google_requests.Request(), setting.GOOGLE_CLIENT_ID
            )
        except ValueError as exc:
            raise InvalidCredentialsException() from exc
        email = identity.get("email", "").lower()
        if not email or identity.get("email_verified") is not True:
            raise InvalidCredentialsException()

        user = await self.repository.get_by_email(email)
        if user is None:
            user = await self.repository.create(
                email=email,
                name=(identity.get("name") or email.split("@")[0])[:100],
                password_hash=hash_password(secrets.token_urlsafe(48)),
                role=UserRole.STUDENT,
                email_verified_at=datetime.now(UTC),
            )
            await self.session.commit()
        elif not user.is_active:
            raise InvalidCredentialsException()
        return TokenRead(access_token=create_access_token(user.id))

    async def logout(self, jti: str, expires_at: datetime) -> None:
        await self.session.execute(
            delete(RevokedTokenOrm).where(RevokedTokenOrm.expires_at <= datetime.now(UTC))
        )
        self.session.add(RevokedTokenOrm(jti=jti, expires_at=expires_at))
        await self.session.commit()
