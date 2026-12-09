"""
Admin Pydantic schemas — Phase 9.2 Admin User Management.
"""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class AdminProfile(BaseModel):
    """Lightweight admin profile — excludes sensitive fields like hashed_password."""

    id: str
    email: str
    full_name: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DashboardStats(BaseModel):
    """Aggregate platform statistics for the admin dashboard."""

    # Users
    total_users: int
    total_volunteers: int
    total_organizers: int
    total_admins: int

    # Events
    total_events: int = 0
    upcoming_events: int = 0
    ongoing_events: int = 0
    completed_events: int = 0
    cancelled_events: int = 0
    active_events: int = 0
    published_events: int = 0
    draft_events: int = 0

    # Applications
    total_applications: int = 0
    pending: int = 0
    accepted: int = 0
    rejected: int = 0
    applications: int = 0
    accepted_applications: int = 0
    rejected_applications: int = 0
    pending_applications: int = 0

    # Certificates & Notifications
    total_certificates_issued: int = 0
    certificates_issued: int = 0
    total_notifications_sent: int = 0
    notifications_sent: int = 0


class MonthlyGrowthData(BaseModel):
    """Monthly growth metrics for a given calendar month."""

    month: int
    month_name: str
    year: int
    new_users: int = 0
    new_volunteers: int = 0
    new_organizers: int = 0
    new_events: int = 0
    new_applications: int = 0
    new_certificates: int = 0


class ActivityFeedItem(BaseModel):
    """Activity log entry for recent system activity feed."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    admin_id: str | None = None
    target_user_id: str | None = None
    target_event_id: str | None = None
    action: str
    detail: dict[str, Any] | None = None
    created_at: datetime


class TopOrganizerItem(BaseModel):
    """Top organizer summary item."""

    organizer_id: str
    organizer_name: str
    organizer_email: str
    events_created: int = 0
    volunteers_served: int = 0
    applications_received: int = 0


class TopEventItem(BaseModel):
    """Top event summary item."""

    event_id: str
    title: str
    category: str
    status: str
    organizer_name: str | None = None
    applications_count: int = 0
    accepted_volunteers_count: int = 0


# ── Phase 9.7: Admin Reports & Export schemas ─────────────────────────────────

class ReportUsersSummary(BaseModel):
    """User summary metrics for reports."""

    total: int = 0
    volunteers: int = 0
    organizers: int = 0
    admins: int = 0


class ReportEventsSummary(BaseModel):
    """Event summary metrics for reports."""

    total: int = 0
    upcoming: int = 0
    ongoing: int = 0
    completed: int = 0
    cancelled: int = 0


class ReportApplicationsSummary(BaseModel):
    """Application summary metrics for reports."""

    total: int = 0
    pending: int = 0
    accepted: int = 0
    rejected: int = 0


class ReportCertificatesSummary(BaseModel):
    """Certificate summary metrics for reports."""

    total_issued: int = 0


class ReportSummary(BaseModel):
    """Full aggregate platform summary for reports."""

    users: ReportUsersSummary
    events: ReportEventsSummary
    applications: ReportApplicationsSummary
    certificates: ReportCertificatesSummary


# ── Phase 9.8: Admin Audit Logs & Activity Timeline schemas ───────────────────

class AuditLogAdminInfo(BaseModel):
    """Compact admin summary info."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: str
    email: str


class AuditLogUserInfo(BaseModel):
    """Compact user summary info."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    full_name: str
    email: str
    role: str


class AuditLogEventInfo(BaseModel):
    """Compact event summary info."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    status: str


class AdminAuditLogSummary(BaseModel):
    """Compact audit log row for list responses."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    admin_id: str
    admin_name: str | None = None
    admin_email: str | None = None
    action: str
    resource_type: str | None = None
    resource_id: str | None = None
    target_name: str | None = None
    created_at: datetime


class AdminAuditLogDetail(BaseModel):
    """Detailed audit log entry with populated entity references."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    action: str
    resource_type: str | None = None
    resource_id: str | None = None
    admin_id: str
    admin: AuditLogAdminInfo | None = None
    target_user_id: str | None = None
    target_user: AuditLogUserInfo | None = None
    target_event_id: str | None = None
    target_event: AuditLogEventInfo | None = None
    detail: dict[str, Any] | None = None
    created_at: datetime


class ActivityTimelineItem(BaseModel):
    """Platform activity timeline item."""

    id: str
    action: str
    title: str
    description: str | None = None
    actor_name: str | None = None
    target_name: str | None = None
    timestamp: datetime
    detail: dict[str, Any] | None = None





# ── Phase 9.2: Admin User Management schemas ──────────────────────────────────

class AdminUserSummary(BaseModel):
    """Compact user row for paginated list responses."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    deleted_at: datetime | None = None


class AdminUserDetail(BaseModel):
    """Full user profile for admin GET /users/{id}."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    phone: str | None = None
    role: str
    is_active: bool
    is_verified: bool
    trust_score: float
    bio: str | None = None
    skills: list[str] | None = None
    profile_image_url: str | None = None
    last_login: datetime | None = None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None
    # organization is not currently modelled; returned as None for organizers
    organization: str | None = None


class UserStatusUpdate(BaseModel):
    """Payload for PATCH /admin/users/{id}/status."""

    is_active: bool


class UserRoleUpdate(BaseModel):
    """Payload for PATCH /admin/users/{id}/role.

    Only volunteer ↔ organizer transitions are permitted.
    Admin role cannot be granted or revoked through this endpoint.
    """

    role: Literal["volunteer", "organizer"]


# ── Phase 9.3: Admin Event Management schemas ─────────────────────────────────

class AdminEventSummary(BaseModel):
    """Compact event row for paginated admin list responses."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    slug: str
    category: str
    location_name: str | None = None
    status: str
    is_featured: bool
    organizer_id: str
    organizer_name: str | None = None
    start_time: datetime
    end_time: datetime
    application_deadline: datetime
    applications_count: int = 0
    volunteers_count: int = 0
    created_at: datetime
    deleted_at: datetime | None = None


class AdminEventDetail(BaseModel):
    """Full event profile for admin GET /events/{id}."""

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
    is_featured: bool
    organizer_id: str
    organizer_name: str | None = None
    organizer_email: str | None = None
    applications_count: int = 0
    volunteers_count: int = 0
    accepted_volunteers: int = 0
    pending_volunteers: int = 0
    certificate_count: int = 0
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class EventStatusUpdate(BaseModel):
    """Payload for PATCH /admin/events/{id}/status.

    Allowed admin status values and valid transitions:
      draft     → approved | rejected | cancelled
      published → approved | rejected | cancelled
      approved  → rejected | cancelled | archived
      rejected  → approved | archived
      cancelled → archived
      archived  → (terminal — no further transitions)
    """

    status: Literal["approved", "rejected", "cancelled", "archived"]


class EventFeatureUpdate(BaseModel):
    """Payload for PATCH /admin/events/{id}/feature."""

    is_featured: bool


# ── Phase 9.4: Admin Organizer Management schemas ─────────────────────────────

class AdminOrganizerSummary(BaseModel):
    """Compact organizer profile for paginated admin list responses."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    phone: str | None = None
    is_verified: bool
    is_active: bool
    is_suspended: bool
    trust_score: float
    total_events: int = 0
    created_at: datetime
    deleted_at: datetime | None = None


class AdminOrganizerDetail(BaseModel):
    """Complete organizer profile for admin GET /organizers/{id}."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    phone: str | None = None
    bio: str | None = None
    profile_image_url: str | None = None
    is_verified: bool
    is_active: bool
    is_suspended: bool
    trust_score: float
    total_events: int = 0
    active_events: int = 0
    completed_events: int = 0
    total_volunteers_served: int = 0
    last_login: datetime | None = None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class OrganizerVerifyUpdate(BaseModel):
    """Payload for PATCH /admin/organizers/{id}/verify."""

    is_verified: bool


class OrganizerStatusUpdate(BaseModel):
    """Payload for PATCH /admin/organizers/{id}/status."""

    status: Literal["activate", "suspend", "reactivate"]


# ── Phase 9.5: Admin Volunteer Management schemas ─────────────────────────────

class AdminVolunteerSummary(BaseModel):
    """Compact volunteer profile for paginated admin list responses."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    phone: str | None = None
    is_verified: bool
    is_active: bool
    is_suspended: bool
    trust_score: float
    last_login: datetime | None = None
    created_at: datetime
    deleted_at: datetime | None = None


class AdminVolunteerDetail(BaseModel):
    """Complete volunteer profile for admin GET /volunteers/{id}."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    phone: str | None = None
    bio: str | None = None
    skills: list[str] | None = []
    profile_image_url: str | None = None
    is_verified: bool
    is_active: bool
    is_suspended: bool
    trust_score: float
    last_login: datetime | None = None
    total_applications: int = 0
    accepted_applications: int = 0
    rejected_applications: int = 0
    completed_events: int = 0
    certificates_earned: int = 0
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class VolunteerStatusUpdate(BaseModel):
    """Payload for PATCH /admin/volunteers/{id}/status."""

    status: Literal["activate", "suspend", "reactivate"]


