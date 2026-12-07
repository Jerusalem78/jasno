from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.exceptions import InactiveUserException, InvalidTokenException
from core.settings import setting
from users.models import UserOrm


password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    expires_at = datetime.now(UTC) + timedelta(
        minutes=setting.ACCESS_TOKEN_EXPIRE_MINUTES,
    )
    payload = {"sub": str(user_id), "exp": expires_at}
    return jwt.encode(payload, setting.SECRET_KEY, algorithm=setting.JWT_ALGORITHM)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db),
) -> UserOrm:
    if credentials is None:
        raise InvalidTokenException()

    try:
        payload = jwt.decode(
            credentials.credentials,
            setting.SECRET_KEY,
            algorithms=[setting.JWT_ALGORITHM],
        )
        user_id = int(payload["sub"])
    except (InvalidTokenError, KeyError, TypeError, ValueError):
        raise InvalidTokenException() from None

    user = await session.get(UserOrm, user_id)
    if user is None:
        raise InvalidTokenException()
    if not user.is_active:
        raise InactiveUserException()
    return user
