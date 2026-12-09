"""
Application Pydantic schemas.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.event import EventRead, EventRoleRead
from app.schemas.user import UserRead


class ApplicationCreate(BaseModel):
    event_id: str
    role_id: str
    motivation_statement: str | None = Field(None, max_length=1000)


class ApplicationStatusUpdate(BaseModel):
    status: Literal["accepted", "rejected", "completed", "cancelled"]


class ApplicationRating(BaseModel):
    rating: float = Field(..., ge=1.0, le=5.0)
    feedback: str | None = Field(None, max_length=1000)


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    volunteer_id: str
    event_id: str
    role_id: str
    status: str
    motivation_statement: str | None = None
    rating: float | None = None
    feedback: str | None = None
    created_at: datetime
    volunteer: UserRead | None = None
    event: EventRead | None = None
    role: EventRoleRead | None = None
