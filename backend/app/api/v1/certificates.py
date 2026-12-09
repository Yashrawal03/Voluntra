"""
Certificate management API endpoints.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_db, require_organizer
from app.core.exceptions import (
    ApplicationNotFoundError,
    BusinessRuleError,
    CertificateNotFoundError,
    ConflictError,
    ResourceOwnershipError,
)
from app.models.application import Application
from app.models.certificate import Certificate
from app.models.user import User
from app.schemas.certificate import CertificateCreate, CertificateRead
from app.schemas.common import StandardResponse
from app.services.notification import NotificationService

router = APIRouter(prefix="/certificates", tags=["Certificates"])


@router.post(
    "/issue/{application_id}",
    response_model=StandardResponse[CertificateRead],
    status_code=status.HTTP_201_CREATED,
)
async def issue_certificate(
    application_id: str,
    payload: CertificateCreate,
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[CertificateRead]:
    """Issue a volunteer certificate for an accepted or completed application (Organizers & Admins only)."""
    stmt = (
        select(Application)
        .options(
            selectinload(Application.event),
            selectinload(Application.certificate),
        )
        .where(Application.id == application_id)
    )
    result = await db.execute(stmt)
    app_obj = result.scalar_one_or_none()

    if not app_obj:
        raise ApplicationNotFoundError()

    if app_obj.event.organizer_id != current_user.id and current_user.role != "admin":
        raise ResourceOwnershipError()

    if app_obj.status not in ("accepted", "completed"):
        raise BusinessRuleError(
            "Certificates can only be issued for accepted or completed applications.",
            code="INVALID_APPLICATION_STATUS",
        )

    if app_obj.certificate:
        raise ConflictError(
            "A certificate has already been issued for this application.",
            code="CERTIFICATE_ALREADY_EXISTS",
        )

    cert_number = f"VOL-{uuid.uuid4().hex[:10].upper()}"
    verification_url = payload.verification_url or f"/certificates/{cert_number}"

    certificate = Certificate(
        application_id=app_obj.id,
        certificate_number=cert_number,
        title=payload.title,
        verification_url=verification_url,
    )
    db.add(certificate)
    await db.flush()
    await db.refresh(certificate)

    if app_obj.volunteer_id:
        await NotificationService.create_notification(
            db=db,
            user_id=app_obj.volunteer_id,
            type="certificate",
            title="Certificate Issued",
            message=f"You have been issued a certificate for '{app_obj.event.title}'.",
            link=f"/certificates/{certificate.certificate_number}",
        )

    return StandardResponse(
        success=True,
        data=CertificateRead.model_validate(certificate),
        message="Certificate issued successfully.",
    )


@router.get("/my", response_model=StandardResponse[list[CertificateRead]])
async def get_my_certificates(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[list[CertificateRead]]:
    """Retrieve all certificates issued to the currently authenticated volunteer."""
    stmt = (
        select(Certificate)
        .join(Application, Certificate.application_id == Application.id)
        .where(Application.volunteer_id == current_user.id)
        .order_by(Certificate.issued_at.desc())
    )
    result = await db.execute(stmt)
    certificates = result.scalars().all()

    return StandardResponse(
        success=True,
        data=[CertificateRead.model_validate(c) for c in certificates],
    )


@router.get("/{certificate_number}", response_model=StandardResponse[CertificateRead])
async def get_certificate_by_number(
    certificate_number: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[CertificateRead]:
    """Public verification endpoint to retrieve certificate details by certificate number."""
    stmt = select(Certificate).where(Certificate.certificate_number == certificate_number)
    result = await db.execute(stmt)
    certificate = result.scalar_one_or_none()

    if not certificate:
        raise CertificateNotFoundError()

    return StandardResponse(
        success=True,
        data=CertificateRead.model_validate(certificate),
    )
