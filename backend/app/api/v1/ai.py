"""
AI Feature Router — Phase 10.1 AI Event Description Generator.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_organizer
from app.core.database import get_db
from app.models.user import User
from app.schemas.ai import (
    AIChatData,
    AIChatRequest,
    DashboardInsightsData,
    EmailGeneratorData,
    EmailGeneratorRequest,
    EventDescriptionData,
    EventDescriptionRequest,
    EventRecommendationData,
    VolunteerMatchingData,
    VolunteerMatchingRequest,
)
from app.schemas.common import StandardResponse
from app.services.ai.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post(
    "/event-description",
    response_model=StandardResponse[EventDescriptionData],
    summary="Generate AI event description",
    description=(
        "Generates a professional, volunteer-friendly event description using AI.\n"
        "Allowed roles: Admin, Organizer.\n"
        "Volunteers will receive HTTP 403 Forbidden."
    ),
)
async def generate_event_description(
    payload: EventDescriptionRequest,
    current_user: Annotated[User, Depends(require_organizer)],
) -> StandardResponse[EventDescriptionData]:
    """Generate event description via pluggable AI service."""
    result = await AIService.generate_event_description(
        payload=payload.model_dump(),
        user=current_user,
    )
    return StandardResponse(
        success=True,
        message="Event description generated successfully.",
        data=EventDescriptionData(**result),
    )


@router.post(
    "/volunteer-matching",
    response_model=StandardResponse[VolunteerMatchingData],
    summary="AI Volunteer Matching Engine",
    description=(
        "Recommends suitable volunteers for an event based on profile, skills, and event requirements.\n"
        "Allowed roles: Admin, Organizer.\n"
        "Volunteers will receive HTTP 403 Forbidden."
    ),
)
async def recommend_volunteers(
    payload: VolunteerMatchingRequest,
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[VolunteerMatchingData]:
    """Recommend best-matching volunteers for an event."""
    result = await AIService.recommend_volunteers(
        db=db,
        event_id=payload.event_id,
        user=current_user,
    )
    return StandardResponse(
        success=True,
        message="Volunteer recommendations generated successfully.",
        data=VolunteerMatchingData(**result),
    )


@router.get(
    "/event-recommendations",
    response_model=StandardResponse[EventRecommendationData],
    summary="AI Event Recommendation System",
    description=(
        "Recommends personalized upcoming events for the authenticated volunteer based on profile, skills, and past applications.\n"
        "Allowed roles: Volunteer.\n"
        "Organizers and Admins will receive HTTP 403 Forbidden."
    ),
)
async def recommend_events(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[EventRecommendationData]:
    """Recommend personalized upcoming events for volunteer."""
    result = await AIService.recommend_events(
        db=db,
        user=current_user,
    )
    return StandardResponse(
        success=True,
        message="Event recommendations generated successfully.",
        data=EventRecommendationData(**result),
    )


@router.post(
    "/email-generator",
    response_model=StandardResponse[EmailGeneratorData],
    summary="AI Email Generator",
    description=(
        "Generates professional email drafts for organizers and admins.\n"
        "Allowed roles: Admin, Organizer.\n"
        "Volunteers will receive HTTP 403 Forbidden."
    ),
)
async def generate_email(
    payload: EmailGeneratorRequest,
    current_user: Annotated[User, Depends(require_organizer)],
) -> StandardResponse[EmailGeneratorData]:
    """Generate professional email draft via AI service."""
    result = await AIService.generate_email(
        payload=payload.model_dump(),
        user=current_user,
    )
    return StandardResponse(
        success=True,
        message="Email generated successfully.",
        data=EmailGeneratorData(**result),
    )


@router.get(
    "/dashboard-insights",
    response_model=StandardResponse[DashboardInsightsData],
    summary="AI Dashboard Insights",
    description=(
        "Generates actionable AI analytics insights for Admins and Organizers based on platform activity.\n"
        "Allowed roles: Admin, Organizer.\n"
        "Volunteers will receive HTTP 403 Forbidden."
    ),
)
async def get_dashboard_insights(
    current_user: Annotated[User, Depends(require_organizer)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[DashboardInsightsData]:
    """Generate dashboard performance insights via AI service."""
    result = await AIService.generate_dashboard_insights(
        db=db,
        user=current_user,
    )
    return StandardResponse(
        success=True,
        message="Dashboard insights generated successfully.",
        data=DashboardInsightsData(**result),
    )


@router.post(
    "/chat",
    response_model=StandardResponse[AIChatData],
    summary="AI Chat Assistant",
    description=(
        "Answers user queries using real platform context scoped by user role.\n"
        "Allowed roles: Volunteer, Organizer, Admin."
    ),
)
async def chat(
    payload: AIChatRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AIChatData]:
    """Process user chat query via AI assistant service."""
    result = await AIService.chat(
        db=db,
        message=payload.message,
        user=current_user,
    )
    return StandardResponse(
        success=True,
        message="Response generated successfully.",
        data=AIChatData(**result),
    )




