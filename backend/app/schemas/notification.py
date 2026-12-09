"""
Notification Pydantic schemas.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationBase(BaseModel):
    type: str = Field(..., max_length=50, description="Type of the notification (e.g., application, event, system)")
    title: str = Field(..., max_length=255, description="Short title for the notification")
    message: str = Field(..., description="Detailed message content")
    link: str | None = Field(None, max_length=500, description="Optional relative or absolute URL to the related resource")


class NotificationCreate(NotificationBase):
    """Schema for internal service to create notifications."""
    user_id: str


class NotificationUpdate(BaseModel):
    """Schema for updating a notification."""
    is_read: bool


class NotificationRead(NotificationBase):
    """Schema for returning a notification to the client."""
    id: str
    user_id: str
    is_read: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UnreadCountResponse(BaseModel):
    """Schema for unread count."""
    count: int
