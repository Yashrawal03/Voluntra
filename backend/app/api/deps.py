"""
FastAPI dependency injection utilities for authentication, authorization, and database access.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import (
    AuthorizationError,
    TokenMissingError,
    UserNotFoundError,
)
from app.core.security import decode_token
from app.models.user import User

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/swagger-login",
    auto_error=False,
)


async def get_current_user(
    db: Annotated[AsyncSession, Depends(get_db)],
    token: Annotated[str | None, Depends(reusable_oauth2)],
) -> User:
    """Extract and validate JWT token from Bearer header and return current User."""
    if not token:
        raise TokenMissingError()

    payload = decode_token(token)
    user_id: str | None = payload.get("sub")
    token_type: str | None = payload.get("type")

    if not user_id or token_type != "access":
        raise TokenMissingError()

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise UserNotFoundError()

    if not user.is_active:
        raise AuthorizationError("Account is inactive.", code="ACCOUNT_INACTIVE")

    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Ensure active user state."""
    return current_user


def require_role(allowed_roles: list[str]) -> Callable:
    """Role-based access control dependency generator."""

    async def role_checker(
        current_user: Annotated[User, Depends(get_current_user)],
    ) -> User:
        if current_user.role not in allowed_roles:
            raise AuthorizationError(
                f"Role '{current_user.role}' is not authorized to perform this action."
            )
        return current_user

    return role_checker


require_organizer = require_role(["organizer", "admin"])
require_admin = require_role(["admin"])
