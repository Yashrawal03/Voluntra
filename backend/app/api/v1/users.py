"""
User management API endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.exceptions import UserNotFoundError
from app.models.user import User
from app.schemas.common import StandardResponse
from app.schemas.user import UserRead, UserUpdate
from app.services.notification import NotificationService

router = APIRouter(prefix="/users", tags=["Users"])


@router.patch("/me", response_model=StandardResponse[UserRead])
async def update_my_profile(
    payload: UserUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[UserRead]:
    """Update profile information for the authenticated user."""
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)

    await db.commit()
    await db.refresh(current_user)

    await NotificationService.create_notification(
        db=db,
        user_id=current_user.id,
        type="system",
        title="Profile Updated",
        message="Your profile information has been successfully updated.",
        link="/profile",
    )

    return StandardResponse(
        success=True,
        data=UserRead.model_validate(current_user),
        message="Profile updated successfully.",
    )


@router.get("/{user_id}", response_model=StandardResponse[UserRead])
async def get_user_by_id(
    user_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[UserRead]:
    """Get public profile of a user by ID."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise UserNotFoundError()

    return StandardResponse(
        success=True,
        data=UserRead.model_validate(user),
    )
