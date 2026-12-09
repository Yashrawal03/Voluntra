"""
Certificate SQLAlchemy model.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.application import Application


class Certificate(Base):
    __tablename__ = "certificates"

    application_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("applications.id"), unique=True, index=True, nullable=False
    )
    certificate_number: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True, nullable=False
    )

    verification_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    application: Mapped["Application"] = relationship("Application", back_populates="certificate")
