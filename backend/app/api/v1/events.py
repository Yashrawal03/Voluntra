"""
Event management API endpoints.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from slugify import slugify
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_db, require_organizer
from app.core.exceptions import EventNotFoundError, ResourceOwnershipError
from app.models.application import Application
from app.models.event import Event, EventRole
from app.models.user import User
from app.schemas.common import PaginatedMeta, PaginatedResponse, StandardResponse
from app.schemas.event import EventCreate, EventRead, EventUpdate
from app.services.notification import NotificationService

router = APIRouter(prefix="/events", tags=["Events"])


@router.post(
    "/",
    response_model=StandardResponse[EventRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_event(
    payload: EventCreate,
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[EventRead]:
    """Create a new volunteer event (Organizers & Admins only)."""
    base_slug = slugify(payload.title)
    unique_slug = f"{base_slug}-{func.substr(func.md5(payload.title), 1, 6)}"

    event = Event(
        title=payload.title,
        slug=unique_slug,
        description=payload.description,
        category=payload.category,
        location_name=payload.location_name,
        latitude=payload.latitude,
        longitude=payload.longitude,
        start_time=payload.start_time,
        end_time=payload.end_time,
        application_deadline=payload.application_deadline,
        cover_image_url=payload.cover_image_url,
        organizer_id=current_user.id,
    )
    db.add(event)
    await db.flush()

    for role_data in payload.roles:
        role = EventRole(
            event_id=event.id,
            role_title=role_data.role_title,
            description=role_data.description,
            required_skills=role_data.required_skills,
            slots_total=role_data.slots_total,
        )
        db.add(role)

    await db.flush()

    # Reload with relationships
    stmt = (
        select(Event)
        .options(selectinload(Event.organizer), selectinload(Event.roles))
        .where(Event.id == event.id)
    )
    result = await db.execute(stmt)
    created_event = result.scalar_one()

    return StandardResponse(
        success=True,
        data=EventRead.model_validate(created_event),
        message="Event created successfully.",
    )


@router.get("/", response_model=PaginatedResponse[EventRead])
async def list_events(
    db: Annotated[AsyncSession, Depends(get_db)],
    category: str | None = Query(None, description="Filter by event category"),
    search: str | None = Query(None, description="Search in title and description"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
) -> PaginatedResponse[EventRead]:
    """List events with optional search filters and pagination."""
    query = select(Event).options(selectinload(Event.organizer), selectinload(Event.roles))

    # Exclude soft-deleted events from public listings
    query = query.where(Event.deleted_at.is_(None))

    if category:
        query = query.where(Event.category == category)
    if search:
        query = query.where(
            Event.title.ilike(f"%{search}%") | Event.description.ilike(f"%{search}%")
        )

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total_items = total_result.scalar_one()

    # Paginate
    offset = (page - 1) * page_size
    query = query.order_by(Event.created_at.desc()).offset(offset).limit(page_size)
    result = await db.execute(query)
    events = result.scalars().all()

    total_pages = (total_items + page_size - 1) // page_size if page_size > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[EventRead.model_validate(e) for e in events],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get("/{event_id}", response_model=StandardResponse[EventRead])
async def get_event(
    event_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[EventRead]:
    """Get single event by ID or slug."""
    stmt = (
        select(Event)
        .options(selectinload(Event.organizer), selectinload(Event.roles))
        .where(
            ((Event.id == event_id) | (Event.slug == event_id))
            & Event.deleted_at.is_(None)
        )
    )
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()

    if not event:
        raise EventNotFoundError()

    return StandardResponse(
        success=True,
        data=EventRead.model_validate(event),
    )


@router.patch("/{event_id}", response_model=StandardResponse[EventRead])
async def update_event(
    event_id: str,
    payload: EventUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[EventRead]:
    """Update event details (organizer ownership required)."""
    stmt = (
        select(Event)
        .options(selectinload(Event.organizer), selectinload(Event.roles))
        .where(Event.id == event_id)
    )
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()

    if not event:
        raise EventNotFoundError()

    if event.organizer_id != current_user.id and current_user.role != "admin":
        raise ResourceOwnershipError()

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)

    await db.flush()
    await db.refresh(event)

    # Notify all volunteers who have applied to this event
    app_res = await db.execute(select(Application.volunteer_id).where(Application.event_id == event.id))
    volunteer_ids = app_res.scalars().all()
    if volunteer_ids:
        await NotificationService.create_bulk_notifications(
            db=db,
            user_ids=volunteer_ids,
            type="event",
            title="Event Updated",
            message=f"The event '{event.title}' has been updated.",
            link=f"/events/{event.slug}",
        )

    return StandardResponse(
        success=True,
        data=EventRead.model_validate(event),
        message="Event updated successfully.",
    )


@router.delete("/{event_id}", response_model=StandardResponse[dict[str, str]])
async def delete_event(
    event_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[dict[str, str]]:
    """Delete an event (organizer ownership or admin required)."""
    stmt = select(Event).where(Event.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()

    if not event:
        raise EventNotFoundError()

    if event.organizer_id != current_user.id and current_user.role != "admin":
        raise ResourceOwnershipError()

    await db.delete(event)
    await db.flush()

    return StandardResponse(
        success=True,
        data={"id": event_id},
        message="Event deleted successfully.",
    )

