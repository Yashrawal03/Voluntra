"""
Admin User Management Service — Phase 9.2.

Contains all business logic for admin operations on users.
Routes remain thin — they only handle HTTP concerns and delegate here.

Business rules enforced:
- Admin cannot deactivate themselves.
- Admin cannot deactivate another admin.
- Admin role cannot be granted or revoked through the role-change endpoint.
- Soft delete sets is_active=False + deleted_at=now; record is preserved.
"""

from datetime import datetime, timezone
from typing import Any

import structlog
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidOperationError, UserNotFoundError
from app.models.audit_log import AuditLog
from app.models.user import User

logger = structlog.get_logger(__name__)

# ── Audit action constants ─────────────────────────────────────────────────────
ACTION_USER_VIEWED = "user_viewed"
ACTION_USER_ACTIVATED = "user_activated"
ACTION_USER_DEACTIVATED = "user_deactivated"
ACTION_USER_ROLE_CHANGED = "user_role_changed"
ACTION_USER_DELETED = "user_deleted"


class AdminUserService:
    """Static async methods for admin user management operations."""

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    async def _get_user_or_404(db: AsyncSession, user_id: str) -> User:
        """Fetch a user by ID or raise UserNotFoundError."""
        result = await db.execute(select(User).where(User.id == user_id))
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
        """Append an audit log entry. Does not commit — caller handles transaction."""
        log = AuditLog(
            admin_id=admin_id,
            target_user_id=target_user_id,
            action=action,
            detail=detail,
        )
        db.add(log)
        await db.flush()
        logger.info(
            "admin_audit",
            admin_id=admin_id,
            target_user_id=target_user_id,
            action=action,
            detail=detail,
        )

    # ── List users ─────────────────────────────────────────────────────────────

    @staticmethod
    async def list_users(
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        role: str | None = None,
        is_active: bool | None = None,
        is_verified: bool | None = None,
        include_deleted: bool = False,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
    ) -> tuple[list[User], int]:
        """Return a paginated, filtered, sorted list of users and the total count.

        Args:
            db: Async DB session.
            page: 1-based page number.
            page_size: Number of results per page.
            search: Case-insensitive substring match on full_name or email.
            role: Filter by exact role value.
            is_active: Filter by active status.
            is_verified: Filter by verification status.
            include_deleted: When False (default), exclude soft-deleted users.
            sort_by: Column to sort by — "created_at" | "full_name" | "email".
            sort_dir: "asc" or "desc".

        Returns:
            Tuple of (list of User objects, total matching count).
        """
        stmt = select(User)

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

        if role is not None:
            stmt = stmt.where(User.role == role)

        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)

        if is_verified is not None:
            stmt = stmt.where(User.is_verified == is_verified)

        # ── Count before pagination ───────────────────────────────────────
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total: int = total_result.scalar_one()

        # ── Sorting ───────────────────────────────────────────────────────
        sort_column_map: dict[str, Any] = {
            "created_at": User.created_at,
            "full_name": User.full_name,
            "email": User.email,
        }
        sort_col = sort_column_map.get(sort_by, User.created_at)
        stmt = stmt.order_by(sort_col.desc() if sort_dir == "desc" else sort_col.asc())

        # ── Pagination ────────────────────────────────────────────────────
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        users = list(result.scalars().all())

        return users, total

    # ── Get single user ────────────────────────────────────────────────────────

    @staticmethod
    async def get_user(
        db: AsyncSession,
        admin_id: str,
        user_id: str,
    ) -> User:
        """Return full user detail and log the view action."""
        user = await AdminUserService._get_user_or_404(db, user_id)
        await AdminUserService._log_action(db, admin_id, user_id, ACTION_USER_VIEWED)
        return user

    # ── Update status ──────────────────────────────────────────────────────────

    @staticmethod
    async def update_status(
        db: AsyncSession,
        admin_id: str,
        user_id: str,
        is_active: bool,
    ) -> User:
        """Activate or deactivate a user.

        Raises:
            InvalidOperationError: If admin tries to deactivate themselves or another admin.
        """
        user = await AdminUserService._get_user_or_404(db, user_id)

        if not is_active:
            if user_id == admin_id:
                raise InvalidOperationError("You cannot deactivate your own account.")
            if user.role == "admin":
                raise InvalidOperationError("Admin accounts cannot be deactivated through this endpoint.")

        user.is_active = is_active
        await db.flush()

        action = ACTION_USER_ACTIVATED if is_active else ACTION_USER_DEACTIVATED
        await AdminUserService._log_action(db, admin_id, user_id, action, {"is_active": is_active})

        return user

    # ── Update role ────────────────────────────────────────────────────────────

    @staticmethod
    async def update_role(
        db: AsyncSession,
        admin_id: str,
        user_id: str,
        new_role: str,
    ) -> User:
        """Change a user's role between volunteer and organizer.

        Raises:
            InvalidOperationError: If the target is an admin, or if the new role
                is admin (role escalation is never allowed through this endpoint).
        """
        user = await AdminUserService._get_user_or_404(db, user_id)

        if user.role == "admin":
            raise InvalidOperationError(
                "Admin role cannot be changed through this endpoint."
            )

        if new_role == "admin":
            raise InvalidOperationError(
                "Cannot promote a user to admin through this endpoint."
            )

        if user.role == new_role:
            raise InvalidOperationError(
                f"User already has the role '{new_role}'."
            )

        old_role = user.role
        user.role = new_role
        await db.flush()

        await AdminUserService._log_action(
            db,
            admin_id,
            user_id,
            ACTION_USER_ROLE_CHANGED,
            {"old_role": old_role, "new_role": new_role},
        )

        return user

    # ── Soft delete ────────────────────────────────────────────────────────────

    @staticmethod
    async def soft_delete(
        db: AsyncSession,
        admin_id: str,
        user_id: str,
    ) -> None:
        """Soft-delete a user: sets is_active=False and deleted_at=now.

        The database record and all associated audit logs are preserved.
        The deleted user cannot log in because get_current_user checks is_active.

        Raises:
            InvalidOperationError: If admin tries to delete themselves or another admin.
        """
        user = await AdminUserService._get_user_or_404(db, user_id)

        if user_id == admin_id:
            raise InvalidOperationError("You cannot delete your own account.")

        if user.role == "admin":
            raise InvalidOperationError("Admin accounts cannot be deleted through this endpoint.")

        now = datetime.now(timezone.utc)
        user.is_active = False
        user.deleted_at = now
        await db.flush()

        await AdminUserService._log_action(
            db,
            admin_id,
            user_id,
            ACTION_USER_DELETED,
            {"deleted_at": now.isoformat()},
        )
