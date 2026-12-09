"""
Notifications API endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.exceptions import ResourceNotFoundError
from app.models.notification import Notification
from app.models.user import User
from app.schemas.common import PaginatedMeta, PaginatedResponse, StandardResponse
from app.schemas.notification import NotificationRead, UnreadCountResponse

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=PaginatedResponse[NotificationRead])
async def get_notifications(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = Query(False),
) -> PaginatedResponse[NotificationRead]:
    """Retrieve notifications for the current user."""
    query = select(Notification).where(Notification.user_id == current_user.id)

    if unread_only:
        query = query.where(Notification.is_read.is_(False))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total_items = total_result.scalar_one()

    # Get items
    offset = (page - 1) * page_size
    items_query = query.order_by(Notification.created_at.desc()).offset(offset).limit(page_size)
    items_result = await db.execute(items_query)
    items = items_result.scalars().all()

    total_pages = (total_items + page_size - 1) // page_size if page_size > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[NotificationRead.model_validate(n) for n in items],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get("/unread-count", response_model=StandardResponse[UnreadCountResponse])
async def get_unread_count(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[UnreadCountResponse]:
    """Get the count of unread notifications for the current user."""
    query = select(func.count()).select_from(Notification).where(
        Notification.user_id == current_user.id,
        Notification.is_read.is_(False)
    )
    result = await db.execute(query)
    count = result.scalar_one()

    return StandardResponse(
        success=True,
        data=UnreadCountResponse(count=count),
    )


@router.patch("/{notification_id}/read", response_model=StandardResponse[NotificationRead])
async def mark_notification_read(
    notification_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[NotificationRead]:
    """Mark a specific notification as read."""
    result = await db.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    )
    notification = result.scalar_one_or_none()

    if not notification:
        raise ResourceNotFoundError("Notification")

    notification.is_read = True
    await db.commit()
    await db.refresh(notification)

    return StandardResponse(
        success=True,
        data=NotificationRead.model_validate(notification),
        message="Notification marked as read."
    )


@router.patch("/read-all", response_model=StandardResponse[None])
async def mark_all_notifications_read(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Mark all unread notifications as read for the current user."""
    await db.execute(
        update(Notification)
        .where(
            Notification.user_id == current_user.id,
            Notification.is_read.is_(False)
        )
        .values(is_read=True)
    )
    await db.commit()

    return StandardResponse(
        success=True,
        data=None,
        message="All notifications marked as read."
    )


@router.delete("/{notification_id}", response_model=StandardResponse[None], status_code=status.HTTP_200_OK)
async def delete_notification(
    notification_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Delete a specific notification."""
    result = await db.execute(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == current_user.id
        )
    )
    notification = result.scalar_one_or_none()

    if not notification:
        raise ResourceNotFoundError("Notification")

    await db.delete(notification)
    await db.commit()

    return StandardResponse(
        success=True,
        data=None,
        message="Notification deleted successfully."
    )
