"""
AI Request & Response Pydantic Schemas — Phase 10.1.

Contains strict payload validation for AI Event Description Generator.
"""

from pydantic import BaseModel, Field


class EventDescriptionRequest(BaseModel):
    """Payload for generating event description."""

    title: str = Field(..., min_length=1, max_length=250, description="Event title (required)")
    category: str = Field(..., min_length=1, max_length=100, description="Event category (required)")
    location: str = Field(..., min_length=1, max_length=250, description="Event location (required)")
    duration: str = Field(..., min_length=1, max_length=100, description="Event duration e.g. '3 Hours' (required)")
    volunteers_needed: int = Field(..., gt=0, description="Number of volunteers needed (positive integer)")
    short_summary: str | None = Field(default=None, max_length=500, description="Short summary (optional)")
    tone: str | None = Field(default="Professional", max_length=50, description="Tone e.g. Professional (optional)")


class EventDescriptionData(BaseModel):
    """Generated description data payload."""

    description: str


# ── Phase 10.2: AI Volunteer Matching Engine schemas ─────────────────────────

class VolunteerMatchingRequest(BaseModel):
    """Request payload for AI volunteer matching."""

    event_id: str = Field(..., min_length=1, description="Event UUID to match volunteers for (required)")


class RecommendedVolunteer(BaseModel):
    """Recommended volunteer entry."""

    id: str
    name: str
    match_score: int = Field(..., ge=0, le=100, description="Match confidence score from 0 to 100")
    reason: str


class VolunteerMatchingData(BaseModel):
    """Response payload for AI volunteer matching."""

    recommended_volunteers: list[RecommendedVolunteer]


# ── Phase 10.3: AI Event Recommendation System schemas ───────────────────────

class RecommendedEvent(BaseModel):
    """Recommended event item for volunteers."""

    event_id: str
    title: str
    match_score: int = Field(..., ge=0, le=100, description="Recommendation match score from 0 to 100")
    reason: str


class EventRecommendationData(BaseModel):
    """Response payload for AI event recommendations."""

    recommended_events: list[RecommendedEvent]


# ── Phase 10.4: AI Email Generator schemas ───────────────────────────────────

from typing import Literal


class EmailGeneratorRequest(BaseModel):
    """Payload for generating AI email drafts."""

    email_type: Literal[
        "volunteer_selection",
        "volunteer_rejection",
        "event_invitation",
        "event_reminder",
        "thank_you",
        "certificate_ready",
        "custom",
    ] = Field(..., description="Supported email type (required)")
    recipient_name: str = Field(..., min_length=1, max_length=150, description="Recipient full name (required)")
    event_name: str | None = Field(default=None, max_length=250, description="Event name (optional)")
    organization_name: str | None = Field(default=None, max_length=150, description="Organization name (optional)")
    tone: str | None = Field(default="Professional", max_length=50, description="Tone e.g. Professional (optional)")
    additional_notes: str | None = Field(default=None, max_length=500, description="Additional notes or instructions (optional)")


class EmailGeneratorData(BaseModel):
    """Response payload for generated email."""

    subject: str
    body: str


# ── Phase 10.5: AI Dashboard Insights schemas ────────────────────────────────

class DashboardInsightsData(BaseModel):
    """Response payload for AI dashboard insights."""

    summary: str = Field(..., description="High-level executive summary of performance metrics")
    insights: list[str] = Field(..., description="Key data insights explaining trends and performance")
    recommendations: list[str] = Field(..., description="Actionable recommendations for improvement")


# ── Phase 10.6: AI Chat Assistant schemas ────────────────────────────────────

class AIChatRequest(BaseModel):
    """Request payload for AI Chat Assistant."""

    message: str = Field(..., min_length=1, max_length=1000, description="User query or message (required)")


class AIChatData(BaseModel):
    """Response payload for AI Chat Assistant."""

    reply: str






