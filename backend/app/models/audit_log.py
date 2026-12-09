"""
AuditLog SQLAlchemy model.

Records every admin action — on users (Phase 9.2) and events (Phase 9.3).
This table is append-only — records are never updated or deleted.

Column semantics:
  admin_id        — the admin who performed the action (NOT NULL, SET NULL on delete)
  target_user_id  — nullable; set for user-management actions
  target_event_id — nullable; set for event-management actions
  action          — string constant (e.g. "user_viewed", "event_deleted")
  detail          — arbitrary JSON context (old_role, new_role, status, etc.)
"""

from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.event import Event
    from app.models.user import User


class AuditLog(Base):
    """Immutable record of an admin action on a user or event."""

    __tablename__ = "audit_logs"

    admin_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=False
    )
    # Nullable — set for user-management actions; None for event-management actions
    target_user_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    # Nullable — set for event-management actions; None for user-management actions
    target_event_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("events.id", ondelete="SET NULL"), nullable=True
    )
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    detail: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=None)

    # Relationships (useful for joins; not required for append-only logging)
    admin: Mapped["User"] = relationship("User", foreign_keys=[admin_id])
    target_user: Mapped["User | None"] = relationship("User", foreign_keys=[target_user_id])
    target_event: Mapped["Event | None"] = relationship("Event", foreign_keys=[target_event_id])
