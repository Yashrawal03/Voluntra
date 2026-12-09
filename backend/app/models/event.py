"""
Event and EventRole SQLAlchemy models.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.application import Application
    from app.models.user import User


class Event(Base):
    __tablename__ = "events"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    location_name: Mapped[str] = mapped_column(String(255), nullable=False)
    latitude: Mapped[float | None] = mapped_column(nullable=True)
    longitude: Mapped[float | None] = mapped_column(nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    application_deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="published", index=True, nullable=False)
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    organizer_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True, nullable=False)

    # ── Phase 9.3 additions ────────────────────────────────────────────────
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), index=True, nullable=True, default=None
    )

    # Relationships
    organizer: Mapped["User"] = relationship("User", back_populates="organized_events")
    roles: Mapped[list["EventRole"]] = relationship(
        "EventRole", back_populates="event", cascade="all, delete-orphan"
    )
    applications: Mapped[list["Application"]] = relationship(
        "Application", back_populates="event", cascade="all, delete-orphan"
    )


class EventRole(Base):
    __tablename__ = "event_roles"

    event_id: Mapped[str] = mapped_column(String(36), ForeignKey("events.id"), nullable=False)
    role_title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    required_skills: Mapped[list[str] | None] = mapped_column(JSON, default=list, nullable=True)
    slots_total: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    slots_filled: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    event: Mapped["Event"] = relationship("Event", back_populates="roles")
    applications: Mapped[list["Application"]] = relationship("Application", back_populates="role")
