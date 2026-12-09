"""
Public Verification endpoints — Phase 11.1.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.common import StandardResponse
from app.schemas.volunteer_id_card import PublicVolunteerVerificationData
from app.services.volunteer_id_card import VolunteerIDCardService

router = APIRouter(prefix="/verify", tags=["Verification"])


@router.get(
    "/{volunteerId}",
    response_model=StandardResponse[PublicVolunteerVerificationData],
    status_code=status.HTTP_200_OK,
    summary="Verify Volunteer ID Card",
    description="Public endpoint to verify a volunteer's digital ID card status.",
)
async def verify_volunteer_id(
    volunteerId: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[PublicVolunteerVerificationData]:
    """Verify volunteer ID card publicly."""
    verification_data = await VolunteerIDCardService.get_public_verification(db, volunteerId)
    return StandardResponse(
        success=True,
        data=verification_data,
        message="Volunteer verification status fetched successfully.",
    )
