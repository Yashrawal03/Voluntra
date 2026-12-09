"""
Certificate Pydantic schemas.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CertificateCreate(BaseModel):
    application_id: str
    title: str = Field(..., min_length=3, max_length=255)
    verification_url: str | None = None


class CertificateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    application_id: str
    certificate_number: str
    title: str
    issued_at: datetime
    verification_url: str | None = None
