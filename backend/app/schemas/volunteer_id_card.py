"""
Digital Volunteer ID Card Pydantic Schemas.
"""

from pydantic import BaseModel, ConfigDict, Field


class VolunteerIDCardData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    volunteer_id: str = Field(..., description="Unique Volunteer Card ID (e.g. VOL-2026-000145)")
    full_name: str = Field(..., description="Full name of the volunteer")
    profile_photo: str | None = Field(None, description="Profile photo URL")
    email: str = Field(..., description="Masked email address (e.g. ya***@gmail.com)")
    phone: str | None = Field(None, description="Masked phone number (e.g. +91 98******21)")
    role: str = Field("Volunteer", description="Role label")
    status: str = Field("Verified", description="Verification status")
    member_since: str = Field(..., description="Date joined in YYYY-MM-DD format")
    badge: str = Field(..., description="Achievement badge level (Bronze, Silver, Gold, Platinum)")
    qr_code_url: str = Field(..., description="Public verification URL for QR code encoding")


class PublicVolunteerVerificationData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    volunteer_id: str = Field(..., description="Unique Volunteer Card ID (e.g. VOL-2026-000145)")
    full_name: str = Field(..., description="Full name of the volunteer")
    profile_photo: str | None = Field(None, description="Profile photo URL")
    role: str = Field("Volunteer", description="Role label")
    status: str = Field("Verified", description="Verification status")
    member_since: str = Field(..., description="Date joined in YYYY-MM-DD format")
    badge: str = Field(..., description="Achievement badge level (Bronze, Silver, Gold, Platinum)")
