"""
Volunteer specific endpoints — Phase 11.1 Digital Volunteer ID Card.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.common import StandardResponse
from app.schemas.volunteer_id_card import VolunteerIDCardData
from app.services.volunteer_id_card import VolunteerIDCardService

router = APIRouter(prefix="/volunteer", tags=["Volunteer"])


@router.get(
    "/id-card",
    response_model=StandardResponse[VolunteerIDCardData],
    status_code=status.HTTP_200_OK,
    summary="Get Volunteer Digital ID Card",
    description="Returns the logged-in verified volunteer's digital ID card with masked personal details.",
)
async def get_my_volunteer_id_card(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[VolunteerIDCardData]:
    """Return digital ID card for current authenticated volunteer."""
    card_data = await VolunteerIDCardService.get_volunteer_id_card(db, current_user)
    return StandardResponse(
        success=True,
        data=card_data,
        message="Volunteer ID card fetched successfully.",
    )
