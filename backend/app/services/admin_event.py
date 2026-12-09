"""
Admin Event Management Service — Phase 9.3.

Contains all business logic for admin operations on events.
Routes remain thin — they only handle HTTP concerns and delegate here.

Business rules enforced:
- Status transitions follow a defined allowed-transition graph.
- "archived" is a terminal state — no further transitions allowed.
- Soft delete sets deleted_at=now; record and applications preserved.
- Audit log entry created for every admin action.
"""

from datetime import datetime, timezone
from typing import Any

import structlog
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import EventNotFoundError, InvalidOperationError
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.event import Event

logger = structlog.get_logger(__name__)

# ── Audit action constants ─────────────────────────────────────────────────────
ACTION_EVENT_VIEWED = "event_viewed"
ACTION_EVENT_APPROVED = "event_approved"
ACTION_EVENT_REJECTED = "event_rejected"
ACTION_EVENT_CANCELLED = "event_cancelled"
ACTION_EVENT_ARCHIVED = "event_archived"
ACTION_EVENT_FEATURED = "event_featured"
ACTION_EVENT_UNFEATURED = "event_unfeatured"
ACTION_EVENT_DELETED = "event_deleted"

# ── Status transition map ──────────────────────────────────────────────────────
# Maps current status → set of valid target admin statuses
VALID_STATUS_TRANSITIONS: dict[str, list[str]] = {
    "draft": ["approved", "rejected", "cancelled"],
    "published": ["approved", "rejected", "cancelled"],
    "approved": ["rejected", "cancelled", "archived"],
    "rejected": ["approved", "archived"],
    "cancelled": ["archived"],
    "archived": [],  # terminal — no further transitions
}

# Map admin status value → audit action constant
STATUS_TO_ACTION: dict[str, str] = {
    "approved": ACTION_EVENT_APPROVED,
    "rejected": ACTION_EVENT_REJECTED,
    "cancelled": ACTION_EVENT_CANCELLED,
    "archived": ACTION_EVENT_ARCHIVED,
}


class AdminEventService:
    """Static async methods for admin event management operations."""

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    async def _get_event_or_404(db: AsyncSession, event_id: str) -> Event:
        """Fetch an event by ID (with organizer eager-loaded) or raise EventNotFoundError."""
        result = await db.execute(
            select(Event)
            .options(selectinload(Event.organizer))
            .where(Event.id == event_id)
        )
        event = result.scalar_one_or_none()
        if not event:
            raise EventNotFoundError()
        return event

    @staticmethod
    async def _get_event_counts(db: AsyncSession, event_id: str) -> dict[str, int]:
        """Return application, volunteer, pending, and certificate counts for an event concurrently."""
        import asyncio
        from app.models.certificate import Certificate

        q_total = db.execute(select(func.count()).where(Application.event_id == event_id))
        q_accepted = db.execute(
            select(func.count()).where(
                Application.event_id == event_id,
                Application.status == "accepted",
            )
        )
        q_pending = db.execute(
            select(func.count()).where(
                Application.event_id == event_id,
                Application.status == "pending",
            )
        )
        q_certs = db.execute(
            select(func.count())
            .select_from(Certificate)
            .join(Application, Certificate.application_id == Application.id)
            .where(Application.event_id == event_id)
        )

        res_total, res_accepted, res_pending, res_certs = await asyncio.gather(
            q_total, q_accepted, q_pending, q_certs
        )

        total_apps = res_total.scalar_one()
        accepted_apps = res_accepted.scalar_one()
        pending_apps = res_pending.scalar_one()
        certs = res_certs.scalar_one()

        return {
            "applications_count": total_apps,
            "volunteers_count": accepted_apps,
            "accepted_volunteers": accepted_apps,
            "pending_volunteers": pending_apps,
            "certificate_count": certs,
        }

    @staticmethod
    async def _log_action(
        db: AsyncSession,
        admin_id: str,
        target_event_id: str,
        action: str,
        detail: dict[str, Any] | None = None,
    ) -> None:
        """Append an event audit log entry. Does not commit — caller handles transaction."""
        log = AuditLog(
            admin_id=admin_id,
            target_event_id=target_event_id,
            action=action,
            detail=detail,
        )
        db.add(log)
        await db.flush()
        logger.info(
            "admin_event_audit",
            admin_id=admin_id,
            target_event_id=target_event_id,
            action=action,
            detail=detail,
        )

    @staticmethod
    def _build_summary(event: Event, counts: dict[str, int]) -> dict[str, Any]:
        """Build a dict compatible with AdminEventSummary (computed fields added)."""
        return {
            "id": event.id,
            "title": event.title,
            "slug": event.slug,
            "category": event.category,
            "location_name": event.location_name,
            "status": event.status,
            "is_featured": event.is_featured,
            "organizer_id": event.organizer_id,
            "organizer_name": event.organizer.full_name if event.organizer else None,
            "start_time": event.start_time,
            "end_time": event.end_time,
            "application_deadline": event.application_deadline,
            "applications_count": counts["applications_count"],
            "volunteers_count": counts["volunteers_count"],
            "created_at": event.created_at,
            "deleted_at": event.deleted_at,
        }

    # ── List events ───────────────────────────────────────────────────────────

    @staticmethod
    async def list_events(
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        organizer_search: str | None = None,
        location_search: str | None = None,
        status: str | None = None,
        category: str | None = None,
        is_featured: bool | None = None,
        upcoming_only: bool = False,
        past_only: bool = False,
        include_deleted: bool = False,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
    ) -> tuple[list[dict[str, Any]], int]:
        """Return paginated, filtered, sorted list of events with computed counts."""
        from app.models.user import User

        stmt = select(Event).options(selectinload(Event.organizer))

        # ── Filters ──────────────────────────────────────────────────────
        if not include_deleted:
            stmt = stmt.where(Event.deleted_at.is_(None))

        if search:
            stmt = stmt.where(Event.title.ilike(f"%{search}%"))

        if organizer_search:
            # Join on organizer to filter by name or email
            stmt = stmt.join(Event.organizer).where(
                or_(
                    User.full_name.ilike(f"%{organizer_search}%"),
                    User.email.ilike(f"%{organizer_search}%"),
                )
            )

        if location_search:
            stmt = stmt.where(Event.location_name.ilike(f"%{location_search}%"))

        if status:
            stmt = stmt.where(Event.status == status)

        if category:
            stmt = stmt.where(Event.category == category)

        if is_featured is not None:
            stmt = stmt.where(Event.is_featured == is_featured)

        now = datetime.now(timezone.utc)
        if upcoming_only:
            stmt = stmt.where(Event.start_time > now)
        if past_only:
            stmt = stmt.where(Event.end_time < now)

        # ── Count before pagination ───────────────────────────────────────
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total: int = total_result.scalar_one()

        # ── Sorting ───────────────────────────────────────────────────────
        sort_column_map: dict[str, Any] = {
            "created_at": Event.created_at,
            "event_date": Event.start_time,
            "title": Event.title,
        }
        sort_col = sort_column_map.get(sort_by, Event.created_at)
        stmt = stmt.order_by(sort_col.desc() if sort_dir == "desc" else sort_col.asc())

        # ── Pagination ────────────────────────────────────────────────────
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        events = list(result.scalars().all())

        # ── Build enriched rows ───────────────────────────────────────────
        rows: list[dict[str, Any]] = []
        for event in events:
            counts = await AdminEventService._get_event_counts(db, event.id)
            rows.append(AdminEventService._build_summary(event, counts))

        return rows, total

    # ── Get single event ──────────────────────────────────────────────────────

    @staticmethod
    async def get_event(db: AsyncSession, admin_id: str, event_id: str) -> dict[str, Any]:
        """Return full event detail with computed counts and log the view."""
        event = await AdminEventService._get_event_or_404(db, event_id)
        counts = await AdminEventService._get_event_counts(db, event_id)

        await AdminEventService._log_action(db, admin_id, event_id, ACTION_EVENT_VIEWED)

        return {
            **AdminEventService._build_summary(event, counts),
            "description": event.description,
            "location_name": event.location_name,
            "latitude": event.latitude,
            "longitude": event.longitude,
            "cover_image_url": event.cover_image_url,
            "organizer_email": event.organizer.email if event.organizer else None,
            "accepted_volunteers": counts["accepted_volunteers"],
            "pending_volunteers": counts["pending_volunteers"],
            "certificate_count": counts["certificate_count"],
            "updated_at": event.updated_at,
        }

    # ── Update status ─────────────────────────────────────────────────────────

    @staticmethod
    async def update_status(
        db: AsyncSession,
        admin_id: str,
        event_id: str,
        new_status: str,
    ) -> Event:
        """Change an event's status following the allowed transition graph.

        Raises:
            InvalidOperationError: If the transition from current → new status is not allowed.
        """
        event = await AdminEventService._get_event_or_404(db, event_id)

        allowed = VALID_STATUS_TRANSITIONS.get(event.status, [])
        if new_status not in allowed:
            if event.status == "archived":
                raise InvalidOperationError(
                    "This event is archived and cannot be transitioned further."
                )
            raise InvalidOperationError(
                f"Cannot transition event from '{event.status}' to '{new_status}'. "
                f"Allowed: {allowed or ['none']}."
            )

        old_status = event.status
        event.status = new_status
        await db.flush()

        action = STATUS_TO_ACTION.get(new_status, "event_status_changed")
        await AdminEventService._log_action(
            db,
            admin_id,
            event_id,
            action,
            {"old_status": old_status, "new_status": new_status},
        )

        return event

    # ── Feature / unfeature ───────────────────────────────────────────────────

    @staticmethod
    async def update_feature(
        db: AsyncSession,
        admin_id: str,
        event_id: str,
        is_featured: bool,
    ) -> Event:
        """Set or clear the featured flag on an event."""
        event = await AdminEventService._get_event_or_404(db, event_id)

        if event.deleted_at is not None:
            raise InvalidOperationError("Cannot feature a soft-deleted event.")

        event.is_featured = is_featured
        await db.flush()

        action = ACTION_EVENT_FEATURED if is_featured else ACTION_EVENT_UNFEATURED
        await AdminEventService._log_action(
            db, admin_id, event_id, action, {"is_featured": is_featured}
        )

        return event

    # ── Soft delete ───────────────────────────────────────────────────────────

    @staticmethod
    async def soft_delete(
        db: AsyncSession,
        admin_id: str,
        event_id: str,
    ) -> None:
        """Soft-delete an event: sets deleted_at=now, preserves all records.

        Raises:
            InvalidOperationError: If the event is already soft-deleted.
        """
        event = await AdminEventService._get_event_or_404(db, event_id)

        if event.deleted_at is not None:
            raise InvalidOperationError("This event has already been deleted.")

        now = datetime.now(timezone.utc)
        event.deleted_at = now
        await db.flush()

        await AdminEventService._log_action(
            db,
            admin_id,
            event_id,
            ACTION_EVENT_DELETED,
            {"deleted_at": now.isoformat()},
        )
