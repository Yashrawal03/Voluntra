"""
Admin Organizer Management Service — Phase 9.4.

Contains all business logic for admin operations on organizers.
Routes remain thin — they only handle HTTP concerns and delegate here.

Business rules enforced:
- Operations apply only to users with role="organizer".
- Suspended organizers have is_active=False and is_suspended=True.
- Soft delete sets deleted_at=now and is_active=False; records/events/applications/logs preserved.
- Audit log entry created for every admin action.
"""

from datetime import datetime, timezone
from typing import Any

import structlog
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidOperationError, UserNotFoundError
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.event import Event
from app.models.user import User

logger = structlog.get_logger(__name__)

# ── Audit action constants ─────────────────────────────────────────────────────
ACTION_ORGANIZER_VIEWED = "organizer_viewed"
ACTION_ORGANIZER_VERIFIED = "organizer_verified"
ACTION_VERIFICATION_REMOVED = "verification_removed"
ACTION_ORGANIZER_SUSPENDED = "organizer_suspended"
ACTION_ORGANIZER_ACTIVATED = "organizer_activated"
ACTION_ORGANIZER_DELETED = "organizer_deleted"


class AdminOrganizerService:
    """Static async methods for admin organizer management operations."""

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    async def _get_organizer_or_404(db: AsyncSession, organizer_id: str) -> User:
        """Fetch a user by ID ensuring role=='organizer', or raise UserNotFoundError."""
        result = await db.execute(
            select(User).where(User.id == organizer_id, User.role == "organizer")
        )
        user = result.scalar_one_or_none()
        if not user:
            raise UserNotFoundError()
        return user

    @staticmethod
    async def _log_action(
        db: AsyncSession,
        admin_id: str,
        target_user_id: str,
        action: str,
        detail: dict[str, Any] | None = None,
    ) -> None:
        """Append an audit log entry for an action on an organizer."""
        log = AuditLog(
            admin_id=admin_id,
            target_user_id=target_user_id,
            action=action,
            detail=detail,
        )
        db.add(log)
        await db.flush()
        logger.info(
            "admin_organizer_audit",
            admin_id=admin_id,
            target_user_id=target_user_id,
            action=action,
            detail=detail,
        )

    # ── List organizers ────────────────────────────────────────────────────────

    @staticmethod
    async def list_organizers(
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        is_verified: bool | None = None,
        is_active: bool | None = None,
        is_suspended: bool | None = None,
        include_deleted: bool = False,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
    ) -> tuple[list[dict[str, Any]], int]:
        """Return paginated, filtered, sorted list of organizers with event counts."""
        stmt = select(User).where(User.role == "organizer")

        # ── Filters ──────────────────────────────────────────────────────
        if not include_deleted:
            stmt = stmt.where(User.deleted_at.is_(None))

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    User.full_name.ilike(pattern),
                    User.email.ilike(pattern),
                )
            )

        if is_verified is not None:
            stmt = stmt.where(User.is_verified == is_verified)

        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)

        if is_suspended is not None:
            stmt = stmt.where(User.is_suspended == is_suspended)

        # ── Count before pagination ───────────────────────────────────────
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total: int = total_result.scalar_one()

        # ── Sorting ───────────────────────────────────────────────────────
        sort_column_map: dict[str, Any] = {
            "created_at": User.created_at,
            "full_name": User.full_name,
            "organization_name": User.full_name,
        }
        sort_col = sort_column_map.get(sort_by, User.created_at)
        stmt = stmt.order_by(sort_col.desc() if sort_dir == "desc" else sort_col.asc())

        # ── Pagination ────────────────────────────────────────────────────
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        organizers = list(result.scalars().all())

        # ── Enrich rows with total_events count (Bulk query to prevent N+1) ───
        if organizers:
            org_ids = [org.id for org in organizers]
            counts_res = await db.execute(
                select(Event.organizer_id, func.count().label("cnt"))
                .where(Event.organizer_id.in_(org_ids))
                .group_by(Event.organizer_id)
            )
            event_counts: dict[str, int] = {row.organizer_id: row.cnt for row in counts_res}
        else:
            event_counts = {}

        rows: list[dict[str, Any]] = []
        for org in organizers:
            total_events: int = event_counts.get(org.id, 0)

            rows.append({
                "id": org.id,
                "email": org.email,
                "full_name": org.full_name,
                "phone": org.phone,
                "is_verified": org.is_verified,
                "is_active": org.is_active,
                "is_suspended": org.is_suspended,
                "trust_score": org.trust_score,
                "total_events": total_events,
                "created_at": org.created_at,
                "deleted_at": org.deleted_at,
            })

        return rows, total

    # ── Get single organizer ───────────────────────────────────────────────────

    @staticmethod
    async def get_organizer(
        db: AsyncSession,
        admin_id: str,
        organizer_id: str,
    ) -> dict[str, Any]:
        """Return complete organizer profile with statistics and log view."""
        org = await AdminOrganizerService._get_organizer_or_404(db, organizer_id)

        # 1. Total events created
        total_events_res = await db.execute(
            select(func.count()).where(Event.organizer_id == org.id)
        )
        total_events: int = total_events_res.scalar_one()

        # 2. Active events (published / approved)
        active_events_res = await db.execute(
            select(func.count()).where(
                Event.organizer_id == org.id,
                Event.status.in_(["published", "approved"]),
            )
        )
        active_events: int = active_events_res.scalar_one()

        # 3. Completed events (past end_time or completed/archived status)
        now = datetime.now(timezone.utc)
        completed_events_res = await db.execute(
            select(func.count()).where(
                Event.organizer_id == org.id,
                or_(Event.end_time < now, Event.status.in_(["completed", "archived"])),
            )
        )
        completed_events: int = completed_events_res.scalar_one()

        # 4. Total volunteers served (accepted applications across all organizer's events)
        volunteers_served_res = await db.execute(
            select(func.count())
            .select_from(Application)
            .join(Event, Application.event_id == Event.id)
            .where(Event.organizer_id == org.id, Application.status == "accepted")
        )
        total_volunteers_served: int = volunteers_served_res.scalar_one()

        await AdminOrganizerService._log_action(
            db, admin_id, organizer_id, ACTION_ORGANIZER_VIEWED
        )

        return {
            "id": org.id,
            "email": org.email,
            "full_name": org.full_name,
            "phone": org.phone,
            "bio": org.bio,
            "profile_image_url": org.profile_image_url,
            "is_verified": org.is_verified,
            "is_active": org.is_active,
            "is_suspended": org.is_suspended,
            "trust_score": org.trust_score,
            "total_events": total_events,
            "active_events": active_events,
            "completed_events": completed_events,
            "total_volunteers_served": total_volunteers_served,
            "last_login": org.last_login,
            "created_at": org.created_at,
            "updated_at": org.updated_at,
            "deleted_at": org.deleted_at,
        }

    # ── Update verification status ─────────────────────────────────────────────

    @staticmethod
    async def update_verification(
        db: AsyncSession,
        admin_id: str,
        organizer_id: str,
        is_verified: bool,
    ) -> User:
        """Verify or remove verification from an organizer account."""
        org = await AdminOrganizerService._get_organizer_or_404(db, organizer_id)

        org.is_verified = is_verified
        await db.flush()

        action = ACTION_ORGANIZER_VERIFIED if is_verified else ACTION_VERIFICATION_REMOVED
        await AdminOrganizerService._log_action(
            db, admin_id, organizer_id, action, {"is_verified": is_verified}
        )

        return org

    # ── Update active / suspension status ──────────────────────────────────────

    @staticmethod
    async def update_status(
        db: AsyncSession,
        admin_id: str,
        organizer_id: str,
        status_action: str,
    ) -> User:
        """Activate, suspend, or reactivate an organizer account.

        Actions:
          - "suspend": sets is_active=False, is_suspended=True
          - "activate" / "reactivate": sets is_active=True, is_suspended=False
        """
        org = await AdminOrganizerService._get_organizer_or_404(db, organizer_id)

        if status_action == "suspend":
            org.is_active = False
            org.is_suspended = True
            action = ACTION_ORGANIZER_SUSPENDED
        elif status_action in ("activate", "reactivate"):
            org.is_active = True
            org.is_suspended = False
            action = ACTION_ORGANIZER_ACTIVATED
        else:
            raise InvalidOperationError(
                f"Invalid status action '{status_action}'. Allowed: activate, suspend, reactivate."
            )

        await db.flush()

        await AdminOrganizerService._log_action(
            db, admin_id, organizer_id, action, {"status_action": status_action}
        )

        return org

    # ── Soft delete organizer ──────────────────────────────────────────────────

    @staticmethod
    async def soft_delete(
        db: AsyncSession,
        admin_id: str,
        organizer_id: str,
    ) -> None:
        """Soft-delete an organizer account.

        Sets deleted_at=now, is_active=False, is_suspended=False.
        Preserves all organized events, applications, certificates, and audit logs.
        """
        org = await AdminOrganizerService._get_organizer_or_404(db, organizer_id)

        if org.deleted_at is not None:
            raise InvalidOperationError("This organizer account is already deleted.")

        now = datetime.now(timezone.utc)
        org.is_active = False
        org.is_suspended = False
        org.deleted_at = now
        await db.flush()

        await AdminOrganizerService._log_action(
            db,
            admin_id,
            organizer_id,
            ACTION_ORGANIZER_DELETED,
            {"deleted_at": now.isoformat()},
        )
