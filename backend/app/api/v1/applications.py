"""
Application management API endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_db, require_organizer
from app.core.exceptions import (
    ApplicationNotFoundError,
    DuplicateApplicationError,
    EventNotFoundError,
    ResourceOwnershipError,
    RoleSlotsFullError,
)
from app.models.application import Application
from app.models.event import Event, EventRole
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationRating,
    ApplicationRead,
    ApplicationStatusUpdate,
)
from app.schemas.common import StandardResponse
from app.services.notification import NotificationService

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("/{application_id}/rate", response_model=StandardResponse[ApplicationRead])
async def rate_application(
    application_id: str,
    payload: ApplicationRating,
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[ApplicationRead]:
    """Rate volunteer performance on a completed or accepted application. Organizers only."""
    stmt = (
        select(Application)
        .options(
            selectinload(Application.volunteer),
            selectinload(Application.event).selectinload(Event.organizer),
            selectinload(Application.event).selectinload(Event.roles),
            selectinload(Application.role),
        )
        .where(Application.id == application_id)
    )
    result = await db.execute(stmt)
    app_obj = result.scalar_one_or_none()

    if not app_obj:
        raise ApplicationNotFoundError()

    if app_obj.event.organizer_id != current_user.id and current_user.role != "admin":
        raise ResourceOwnershipError()

    app_obj.rating = payload.rating
    app_obj.feedback = payload.feedback

    # Update volunteer's trust score based on average rating
    volunteer = app_obj.volunteer
    if volunteer:
        ratings_stmt = select(Application.rating).where(
            Application.volunteer_id == volunteer.id,
            Application.rating.isnot(None),
        )
        ratings_res = await db.execute(ratings_stmt)
        ratings = [r for r in ratings_res.scalars().all() if r is not None]
        ratings.append(payload.rating)
        volunteer.trust_score = round(sum(ratings) / len(ratings), 2)

    await db.flush()

    return StandardResponse(
        success=True,
        data=ApplicationRead.model_validate(app_obj),
        message="Application rated successfully.",
    )


@router.post(
    "/",
    response_model=StandardResponse[ApplicationRead],
    status_code=status.HTTP_201_CREATED,
)
async def submit_application(
    payload: ApplicationCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[ApplicationRead]:
    """Submit an application for a specific role in an event."""
    # Verify event and role exist
    event_res = await db.execute(select(Event).where(Event.id == payload.event_id))
    event = event_res.scalar_one_or_none()
    if not event:
        raise EventNotFoundError()

    role_res = await db.execute(
        select(EventRole).where(
            EventRole.id == payload.role_id, EventRole.event_id == payload.event_id
        )
    )
    role = role_res.scalar_one_or_none()
    if not role:
        raise ApplicationNotFoundError()

    if role.slots_filled >= role.slots_total:
        raise RoleSlotsFullError()

    # Check for duplicate active application
    existing = await db.execute(
        select(Application).where(
            Application.volunteer_id == current_user.id,
            Application.event_id == payload.event_id,
            Application.role_id == payload.role_id,
        )
    )
    if existing.scalar_one_or_none():
        raise DuplicateApplicationError()

    app_obj = Application(
        volunteer_id=current_user.id,
        event_id=payload.event_id,
        role_id=payload.role_id,
        motivation_statement=payload.motivation_statement,
        status="pending",
    )
    db.add(app_obj)
    await db.flush()

    # Load relationships
    stmt = (
        select(Application)
        .options(
            selectinload(Application.volunteer),
            selectinload(Application.event).selectinload(Event.organizer),
            selectinload(Application.event).selectinload(Event.roles),
            selectinload(Application.role),
        )
        .where(Application.id == app_obj.id)
    )
    res = await db.execute(stmt)
    full_app = res.scalar_one()

    # Emit notification to the organizer
    if full_app.event and full_app.event.organizer_id:
        await NotificationService.create_notification(
            db=db,
            user_id=full_app.event.organizer_id,
            type="application",
            title="New Application Received",
            message=f"You have a new application for the event '{full_app.event.title}'.",
            link=f"/events/{full_app.event.id}/applications",
        )

    return StandardResponse(
        success=True,
        data=ApplicationRead.model_validate(full_app),
        message="Application submitted successfully.",
    )


@router.get("/my", response_model=StandardResponse[list[ApplicationRead]])
async def get_my_applications(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[list[ApplicationRead]]:
    """List all applications submitted by current authenticated volunteer."""
    stmt = (
        select(Application)
        .options(
            selectinload(Application.volunteer),
            selectinload(Application.event).selectinload(Event.organizer),
            selectinload(Application.event).selectinload(Event.roles),
            selectinload(Application.role),
        )
        .where(Application.volunteer_id == current_user.id)
        .order_by(Application.created_at.desc())
    )
    result = await db.execute(stmt)
    apps = result.scalars().all()

    return StandardResponse(
        success=True,
        data=[ApplicationRead.model_validate(a) for a in apps],
    )


@router.patch("/{application_id}/status", response_model=StandardResponse[ApplicationRead])
async def update_application_status(
    application_id: str,
    payload: ApplicationStatusUpdate,
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[ApplicationRead]:
    """Update application status (Accept / Reject / Complete). Organizers only."""
    stmt = (
        select(Application)
        .options(
            selectinload(Application.volunteer),
            selectinload(Application.event).selectinload(Event.organizer),
            selectinload(Application.event).selectinload(Event.roles),
            selectinload(Application.role),
        )
        .where(Application.id == application_id)
    )
    result = await db.execute(stmt)
    app_obj = result.scalar_one_or_none()

    if not app_obj:
        raise ApplicationNotFoundError()

    if app_obj.event.organizer_id != current_user.id and current_user.role != "admin":
        raise ResourceOwnershipError()

    old_status = app_obj.status
    new_status = payload.status

    if old_status != "accepted" and new_status == "accepted":
        if app_obj.role.slots_filled >= app_obj.role.slots_total:
            raise RoleSlotsFullError()
        app_obj.role.slots_filled += 1
    elif old_status == "accepted" and new_status != "accepted":
        if app_obj.role.slots_filled > 0:
            app_obj.role.slots_filled -= 1

    app_obj.status = new_status
    await db.flush()

    # Emit notification to the volunteer
    if app_obj.volunteer_id:
        await NotificationService.create_notification(
            db=db,
            user_id=app_obj.volunteer_id,
            type="application",
            title=f"Application {new_status.capitalize()}",
            message=f"Your application for '{app_obj.event.title}' has been {new_status}.",
            link="/applications/my",
        )

    return StandardResponse(
        success=True,
        data=ApplicationRead.model_validate(app_obj),
        message=f"Application status updated to {new_status}.",
    )


@router.get("/event/{event_id}", response_model=StandardResponse[list[ApplicationRead]])
async def get_event_applications(
    event_id: str,
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[list[ApplicationRead]]:
    """List all applications submitted for a specific event (Organizers & Admins only)."""
    event_res = await db.execute(select(Event).where(Event.id == event_id))
    event = event_res.scalar_one_or_none()

    if not event:
        raise EventNotFoundError()

    if event.organizer_id != current_user.id and current_user.role != "admin":
        raise ResourceOwnershipError()

    stmt = (
        select(Application)
        .options(
            selectinload(Application.volunteer),
            selectinload(Application.event).selectinload(Event.organizer),
            selectinload(Application.event).selectinload(Event.roles),
            selectinload(Application.role),
        )
        .where(Application.event_id == event_id)
        .order_by(Application.created_at.desc())
    )
    result = await db.execute(stmt)
    apps = result.scalars().all()

    return StandardResponse(
        success=True,
        data=[ApplicationRead.model_validate(a) for a in apps],
    )

