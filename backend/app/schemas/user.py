"""
User Pydantic schemas.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str
    phone: str | None = None
    role: str
    is_active: bool
    is_verified: bool
    trust_score: float
    bio: str | None = None
    skills: list[str] | None = []
    profile_image_url: str | None = None
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    bio: str | None = None
    skills: list[str] | None = None
    profile_image_url: str | None = None
