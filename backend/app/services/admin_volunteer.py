"""
Admin Volunteer Management Service — Phase 9.5.

Contains all business logic for admin operations on volunteers.
Routes remain thin — they only handle HTTP concerns and delegate here.

Business rules enforced:
- Operations apply only to users with role="volunteer".
- Suspended volunteers have is_active=False and is_suspended=True.
- Soft delete sets deleted_at=now and is_active=False; applications/certificates/logs preserved.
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
from app.models.certificate import Certificate
from app.models.event import Event
from app.models.user import User

logger = structlog.get_logger(__name__)

# ── Audit action constants ─────────────────────────────────────────────────────
ACTION_VOLUNTEER_VIEWED = "volunteer_viewed"
ACTION_VOLUNTEER_SUSPENDED = "volunteer_suspended"
ACTION_VOLUNTEER_ACTIVATED = "volunteer_activated"
ACTION_VOLUNTEER_DELETED = "volunteer_deleted"


class AdminVolunteerService:
    """Static async methods for admin volunteer management operations."""

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    async def _get_volunteer_or_404(db: AsyncSession, volunteer_id: str) -> User:
        """Fetch a user by ID ensuring role=='volunteer', or raise UserNotFoundError."""
        result = await db.execute(
            select(User).where(User.id == volunteer_id, User.role == "volunteer")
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
        """Append an audit log entry for an action on a volunteer."""
        log = AuditLog(
            admin_id=admin_id,
            target_user_id=target_user_id,
            action=action,
            detail=detail,
        )
        db.add(log)
        await db.flush()
        logger.info(
            "admin_volunteer_audit",
            admin_id=admin_id,
            target_user_id=target_user_id,
            action=action,
            detail=detail,
        )

    # ── List volunteers ────────────────────────────────────────────────────────

    @staticmethod
    async def list_volunteers(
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
        """Return paginated, filtered, sorted list of volunteers."""
        stmt = select(User).where(User.role == "volunteer")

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
            "name": User.full_name,
            "last_login": User.last_login,
        }
        sort_col = sort_column_map.get(sort_by, User.created_at)
        stmt = stmt.order_by(sort_col.desc() if sort_dir == "desc" else sort_col.asc())

        # ── Pagination ────────────────────────────────────────────────────
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        volunteers = list(result.scalars().all())

        rows = [
            {
                "id": vol.id,
                "email": vol.email,
                "full_name": vol.full_name,
                "phone": vol.phone,
                "is_verified": vol.is_verified,
                "is_active": vol.is_active,
                "is_suspended": vol.is_suspended,
                "trust_score": vol.trust_score,
                "last_login": vol.last_login,
                "created_at": vol.created_at,
                "deleted_at": vol.deleted_at,
            }
            for vol in volunteers
        ]

        return rows, total

    # ── Get single volunteer ───────────────────────────────────────────────────

    @staticmethod
    async def get_volunteer(
        db: AsyncSession,
        admin_id: str,
        volunteer_id: str,
    ) -> dict[str, Any]:
        """Return complete volunteer profile with statistics and log view."""
        vol = await AdminVolunteerService._get_volunteer_or_404(db, volunteer_id)

        # 1. Total applications
        total_apps_res = await db.execute(
            select(func.count()).where(Application.volunteer_id == vol.id)
        )
        total_applications: int = total_apps_res.scalar_one()

        # 2. Accepted applications
        accepted_apps_res = await db.execute(
            select(func.count()).where(
                Application.volunteer_id == vol.id, Application.status == "accepted"
            )
        )
        accepted_applications: int = accepted_apps_res.scalar_one()

        # 3. Rejected applications
        rejected_apps_res = await db.execute(
            select(func.count()).where(
                Application.volunteer_id == vol.id, Application.status == "rejected"
            )
        )
        rejected_applications: int = rejected_apps_res.scalar_one()

        # 4. Completed events (accepted apps for events past end_time or completed/archived)
        now = datetime.now(timezone.utc)
        completed_events_res = await db.execute(
            select(func.count())
            .select_from(Application)
            .join(Event, Application.event_id == Event.id)
            .where(
                Application.volunteer_id == vol.id,
                Application.status == "accepted",
                or_(Event.end_time < now, Event.status.in_(["completed", "archived"])),
            )
        )
        completed_events: int = completed_events_res.scalar_one()

        # 5. Certificates earned
        certs_res = await db.execute(
            select(func.count())
            .select_from(Certificate)
            .join(Application, Certificate.application_id == Application.id)
            .where(Application.volunteer_id == vol.id)
        )
        certificates_earned: int = certs_res.scalar_one()

        await AdminVolunteerService._log_action(
            db, admin_id, volunteer_id, ACTION_VOLUNTEER_VIEWED
        )

        return {
            "id": vol.id,
            "email": vol.email,
            "full_name": vol.full_name,
            "phone": vol.phone,
            "bio": vol.bio,
            "skills": vol.skills,
            "profile_image_url": vol.profile_image_url,
            "is_verified": vol.is_verified,
            "is_active": vol.is_active,
            "is_suspended": vol.is_suspended,
            "trust_score": vol.trust_score,
            "last_login": vol.last_login,
            "total_applications": total_applications,
            "accepted_applications": accepted_applications,
            "rejected_applications": rejected_applications,
            "completed_events": completed_events,
            "certificates_earned": certificates_earned,
            "created_at": vol.created_at,
            "updated_at": vol.updated_at,
            "deleted_at": vol.deleted_at,
        }

    # ── Update active / suspension status ──────────────────────────────────────

    @staticmethod
    async def update_status(
        db: AsyncSession,
        admin_id: str,
        volunteer_id: str,
        status_action: str,
    ) -> User:
        """Activate, suspend, or reactivate a volunteer account.

        Actions:
          - "suspend": sets is_active=False, is_suspended=True
          - "activate" / "reactivate": sets is_active=True, is_suspended=False
        """
        vol = await AdminVolunteerService._get_volunteer_or_404(db, volunteer_id)

        if status_action == "suspend":
            vol.is_active = False
            vol.is_suspended = True
            action = ACTION_VOLUNTEER_SUSPENDED
        elif status_action in ("activate", "reactivate"):
            vol.is_active = True
            vol.is_suspended = False
            action = ACTION_VOLUNTEER_ACTIVATED
        else:
            raise InvalidOperationError(
                f"Invalid status action '{status_action}'. Allowed: activate, suspend, reactivate."
            )

        await db.flush()

        await AdminVolunteerService._log_action(
            db, admin_id, volunteer_id, action, {"status_action": status_action}
        )

        return vol

    # ── Soft delete volunteer ──────────────────────────────────────────────────

    @staticmethod
    async def soft_delete(
        db: AsyncSession,
        admin_id: str,
        volunteer_id: str,
    ) -> None:
        """Soft-delete a volunteer account.

        Sets deleted_at=now, is_active=False, is_suspended=False.
        Preserves all applications, certificates, and audit logs.
        """
        vol = await AdminVolunteerService._get_volunteer_or_404(db, volunteer_id)

        if vol.deleted_at is not None:
            raise InvalidOperationError("This volunteer account is already deleted.")

        now = datetime.now(timezone.utc)
        vol.is_active = False
        vol.is_suspended = False
        vol.deleted_at = now
        await db.flush()

        await AdminVolunteerService._log_action(
            db,
            admin_id,
            volunteer_id,
            ACTION_VOLUNTEER_DELETED,
            {"deleted_at": now.isoformat()},
        )
