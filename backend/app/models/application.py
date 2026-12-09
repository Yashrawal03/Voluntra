"""
Application SQLAlchemy model.
"""

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.certificate import Certificate
    from app.models.event import Event, EventRole
    from app.models.user import User


class Application(Base):
    __tablename__ = "applications"

    volunteer_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True, nullable=False)
    event_id: Mapped[str] = mapped_column(String(36), ForeignKey("events.id"), index=True, nullable=False)
    role_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("event_roles.id"), index=True, nullable=True)

    status: Mapped[str] = mapped_column(String(50), default="pending", index=True, nullable=False)
    motivation_statement: Mapped[str | None] = mapped_column(Text, nullable=True)

    rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    volunteer: Mapped["User"] = relationship("User", back_populates="applications")
    event: Mapped["Event"] = relationship("Event", back_populates="applications")
    role: Mapped["EventRole"] = relationship("EventRole", back_populates="applications")
    certificate: Mapped["Certificate | None"] = relationship(
        "Certificate", back_populates="application", uselist=False, cascade="all, delete-orphan"
    )
