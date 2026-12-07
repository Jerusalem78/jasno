from datetime import UTC, datetime

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from core.enums import UserRole
from core.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from authentication.schemas import LoginRequest, TokenRead
from authentication.models import RevokedTokenOrm
from authentication.security import create_access_token, hash_password, verify_password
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

    async def logout(self, jti: str, expires_at: datetime) -> None:
        await self.session.execute(
            delete(RevokedTokenOrm).where(RevokedTokenOrm.expires_at <= datetime.now(UTC))
        )
        self.session.add(RevokedTokenOrm(jti=jti, expires_at=expires_at))
        await self.session.commit()
