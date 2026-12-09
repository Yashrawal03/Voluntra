"""
Event and EventRole Pydantic schemas.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserRead


class EventRoleCreate(BaseModel):
    role_title: str = Field(..., min_length=2, max_length=255)
    description: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    slots_total: int = Field(1, ge=1)


class EventRoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    event_id: str
    role_title: str
    description: str | None = None
    required_skills: list[str] | None = []
    slots_total: int
    slots_filled: int
    created_at: datetime


class EventCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10)
    category: str = Field(..., min_length=2, max_length=100)
    location_name: str = Field(..., min_length=2, max_length=255)
    latitude: float | None = None
    longitude: float | None = None
    start_time: datetime
    end_time: datetime
    application_deadline: datetime
    cover_image_url: str | None = None
    roles: list[EventRoleCreate] = Field(default_factory=list)


class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    category: str | None = None
    location_name: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    application_deadline: datetime | None = None
    status: str | None = None
    cover_image_url: str | None = None


class EventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    slug: str
    description: str
    category: str
    location_name: str
    latitude: float | None = None
    longitude: float | None = None
    start_time: datetime
    end_time: datetime
    application_deadline: datetime
    status: str
    cover_image_url: str | None = None
    organizer_id: str
    organizer: UserRead | None = None
    roles: list[EventRoleRead] = Field(default_factory=list)
    created_at: datetime
