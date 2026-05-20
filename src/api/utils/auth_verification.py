"""Authentication helpers for dependency injection.

Provides `verify_access_token`, `get_current_user` and
`get_current_admin_user` which are intended to be used as FastAPI
dependencies in route handlers. Keeps JWT and DB lookup logic
centralised for reuse.
"""

from fastapi import Depends
from src.api.core.exceptions.job_exceptions import InvalidTokenException, UnauthorizedException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

import jwt
from sqlalchemy import select

from src.api.data.clients.postgres import database
from src.api.data.models.postgres import User
from src.api.data.models.postgres import UserRole
from src.api.config.dbconfig import settings
from src.api.schemas.repsonse_schema import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='http://localhost:8000/login')

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes


def verify_access_token(token: str, credentials_exception):
    """Decode and validate a JWT access token.

    Returns a `TokenData` object on success or raises `credentials_exception`.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id = payload.get("user_id")
        if id is None:
            raise credentials_exception
        token_data = TokenData(id=id)
    except Exception:
        raise credentials_exception

    return token_data


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(database.get_db)):
    """FastAPI dependency to resolve the current authenticated user.

    Raises `InvalidTokenException` if token is invalid or user missing/inactive.
    """
    credentials_exception = InvalidTokenException()

    token_data = verify_access_token(token, credentials_exception)

    result = await db.execute(select(User).where(User.id == token_data.id))
    user = result.scalars().first()

    if not user or not user.is_active:
        raise credentials_exception

    return user


async def get_current_admin_user(current_user: User = Depends(get_current_user)):
    """FastAPI dependency that ensures the current user has an admin role."""
    admin_exception = UnauthorizedException()

    if current_user.role != UserRole.ADMIN:
        raise admin_exception

    return current_user
