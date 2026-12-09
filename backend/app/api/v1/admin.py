"""
Admin API endpoints — authentication, profile, dashboard statistics,
and Phase 9.2 user management.

Public (no auth required):
  POST /admin/login       — dedicated admin login, rejects non-admin roles with 403.

Protected (require_admin):
  GET  /admin/me          — admin profile
  GET  /admin/dashboard   — platform statistics

  GET    /admin/users              — paginated, searchable, filterable user list
  GET    /admin/users/{user_id}    — full user detail
  PATCH  /admin/users/{user_id}/status — activate / deactivate user
  PATCH  /admin/users/{user_id}/role   — change role (volunteer ↔ organizer only)
  DELETE /admin/users/{user_id}    — soft delete
"""

import math
from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, require_admin
from app.core.config import settings
from app.core.exceptions import AdminAccessDeniedError, InvalidCredentialsError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
)
from app.models.user import User
from app.schemas.admin import (
    ActivityFeedItem,
    ActivityTimelineItem,
    AdminAuditLogDetail,
    AdminAuditLogSummary,
    AdminEventDetail,
    AdminEventSummary,
    AdminOrganizerDetail,
    AdminOrganizerSummary,
    AdminProfile,
    AdminUserDetail,
    AdminUserSummary,
    AdminVolunteerDetail,
    AdminVolunteerSummary,
    DashboardStats,
    EventFeatureUpdate,
    EventStatusUpdate,
    MonthlyGrowthData,
    OrganizerStatusUpdate,
    OrganizerVerifyUpdate,
    ReportSummary,
    TopEventItem,
    TopOrganizerItem,
    UserRoleUpdate,
    UserStatusUpdate,
    VolunteerStatusUpdate,
)
from app.schemas.auth import AdminLogin, TokenResponse
from app.schemas.common import PaginatedMeta, PaginatedResponse, StandardResponse
from app.schemas.volunteer_id_card import VolunteerIDCardData
from app.services.admin_audit import AdminAuditService
from app.services.admin_dashboard import AdminDashboardService
from app.services.admin_event import AdminEventService
from app.services.admin_organizer import AdminOrganizerService
from app.services.admin_reports import AdminReportsService
from app.services.admin_user import AdminUserService
from app.services.admin_volunteer import AdminVolunteerService

router = APIRouter(prefix="/admin", tags=["Admin"])



# ── Public: Admin Login ────────────────────────────────────────────────────────

@router.post(
    "/login",
    response_model=StandardResponse[TokenResponse],
    summary="Admin login",
    description=(
        "Authenticate with admin credentials. "
        "Returns a JWT access token and refresh token. "
        "Returns **403** if the account exists but is not an admin."
    ),
)
async def admin_login(
    payload: AdminLogin,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[TokenResponse]:
    """Dedicated login for admin accounts only.

    - **401** – email not found or wrong password (deliberately vague).
    - **403** – account found but role is not 'admin'.
    """
    from datetime import datetime, timezone

    result = await db.execute(select(User).where(User.email == payload.email.lower()))
    user = result.scalar_one_or_none()

    # Step 1 & 2: verify user exists and password matches
    if not user or not verify_password(payload.password, user.hashed_password):
        raise InvalidCredentialsError()

    # Step 3: enforce admin-only access
    if user.role != "admin":
        raise AdminAccessDeniedError()

    # Record last_login timestamp
    user.last_login = datetime.now(timezone.utc)
    await db.flush()

    access_token = create_access_token(subject=user.id, claims={"role": user.role})
    refresh_token = create_refresh_token(subject=user.id)

    return StandardResponse(
        success=True,
        data=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
        message="Admin login successful.",
    )


# ── Protected: Admin Profile & Dashboard ──────────────────────────────────────

@router.get(
    "/me",
    response_model=StandardResponse[AdminProfile],
    summary="Get admin profile",
    description="Returns the profile of the currently authenticated admin user.",
)
async def get_admin_profile(
    current_admin: Annotated[User, Depends(require_admin)],
) -> StandardResponse[AdminProfile]:
    """Return the authenticated admin's profile."""
    return StandardResponse(
        success=True,
        data=AdminProfile.model_validate(current_admin),
    )


@router.get(
    "/dashboard",
    response_model=StandardResponse[DashboardStats],
    summary="Admin dashboard statistics overview",
    description=(
        "Returns real-time aggregate platform statistics including users breakdown, "
        "events status, applications funnel, certificates issued, and notifications sent."
    ),
)
async def get_dashboard(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[DashboardStats]:
    """Compute and return live dashboard overview statistics."""
    stats = await AdminDashboardService.get_overview_stats(db, admin_id=current_admin.id)
    return StandardResponse(success=True, data=DashboardStats(**stats))


@router.get(
    "/dashboard/growth",
    response_model=StandardResponse[list[MonthlyGrowthData]],
    summary="Admin dashboard monthly growth analytics",
    description=(
        "Returns 12-month platform growth analytics (new users, volunteers, organizers, events, "
        "applications, certificates) for a given calendar year (defaults to current year)."
    ),
)
async def get_dashboard_growth(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    year: int | None = Query(default=None, description="Calendar year (e.g. 2026)"),
) -> StandardResponse[list[MonthlyGrowthData]]:
    """Return 12-month growth analytics."""
    data = await AdminDashboardService.get_growth_analytics(db, year=year)
    return StandardResponse(
        success=True,
        data=[MonthlyGrowthData(**item) for item in data],
    )


@router.get(
    "/dashboard/activity",
    response_model=PaginatedResponse[ActivityFeedItem],
    summary="Admin dashboard recent activity feed",
    description=(
        "Returns a paginated list of recent system audit activities (newest first). "
        "Tracks organizer registrations, event approvals, volunteer applications, certificate issuances, etc."
    ),
)
async def get_dashboard_activity(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[ActivityFeedItem]:
    """Return paginated recent activity feed."""
    rows, total = await AdminDashboardService.get_activity_feed(
        db, page=page, page_size=page_size
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[ActivityFeedItem(**row) for row in rows],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get(
    "/dashboard/top-organizers",
    response_model=StandardResponse[list[TopOrganizerItem]],
    summary="Top performing organizers",
    description="Returns top organizers ranked by events created, volunteers served, and applications received.",
)
async def get_top_organizers(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(default=5, ge=1, le=50, description="Maximum number of items to return"),
) -> StandardResponse[list[TopOrganizerItem]]:
    """Return top organizers."""
    rows = await AdminDashboardService.get_top_organizers(db, limit=limit)
    return StandardResponse(
        success=True,
        data=[TopOrganizerItem(**row) for row in rows],
    )


@router.get(
    "/dashboard/top-events",
    response_model=StandardResponse[list[TopEventItem]],
    summary="Most popular events",
    description="Returns top events ranked by applications count and accepted volunteers count.",
)
async def get_top_events(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(default=5, ge=1, le=50, description="Maximum number of items to return"),
) -> StandardResponse[list[TopEventItem]]:
    """Return top events."""
    rows = await AdminDashboardService.get_top_events(db, limit=limit)
    return StandardResponse(
        success=True,
        data=[TopEventItem(**row) for row in rows],
    )


# ── Protected: Admin User Management (Phase 9.2) ──────────────────────────────

@router.get(
    "/users",
    response_model=PaginatedResponse[AdminUserSummary],
    summary="List all users",
    description=(
        "Returns a paginated list of all users. Supports search (name/email), "
        "filtering by role / active status / verified status, and sorting. "
        "Soft-deleted users are excluded by default."
    ),
)
async def list_users(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(default=None, description="Search by name or email"),
    role: str | None = Query(default=None, description="Filter by role (volunteer/organizer/admin)"),
    is_active: bool | None = Query(default=None, description="Filter by active status"),
    is_verified: bool | None = Query(default=None, description="Filter by verification status"),
    include_deleted: bool = Query(default=False, description="Include soft-deleted users"),
    sort_by: str = Query(
        default="created_at",
        description="Sort field: created_at | full_name | email",
    ),
    sort_dir: str = Query(default="desc", description="Sort direction: asc | desc"),
) -> PaginatedResponse[AdminUserSummary]:
    """List users with pagination, search, filter, and sort."""
    users, total = await AdminUserService.list_users(
        db,
        page=page,
        page_size=page_size,
        search=search,
        role=role,
        is_active=is_active,
        is_verified=is_verified,
        include_deleted=include_deleted,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[AdminUserSummary.model_validate(u) for u in users],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get(
    "/users/{user_id}",
    response_model=StandardResponse[AdminUserDetail],
    summary="Get user detail",
    description=(
        "Returns the complete profile of a user by ID. "
        "Also creates an audit log entry for the view action."
    ),
)
async def get_user(
    user_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminUserDetail]:
    """Get full user profile (admin only). Returns 404 if not found."""
    user = await AdminUserService.get_user(db, admin_id=current_admin.id, user_id=user_id)
    return StandardResponse(
        success=True,
        data=AdminUserDetail.model_validate(user),
    )


@router.patch(
    "/users/{user_id}/status",
    response_model=StandardResponse[AdminUserSummary],
    summary="Update user active status",
    description=(
        "Activate or deactivate a user account. "
        "**Cannot** deactivate yourself or another admin."
    ),
)
async def update_user_status(
    user_id: str,
    payload: UserStatusUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminUserSummary]:
    """Activate or deactivate a user. Returns 409 for invalid operations."""
    user = await AdminUserService.update_status(
        db, admin_id=current_admin.id, user_id=user_id, is_active=payload.is_active
    )
    return StandardResponse(
        success=True,
        data=AdminUserSummary.model_validate(user),
        message=f"User {'activated' if payload.is_active else 'deactivated'} successfully.",
    )


@router.patch(
    "/users/{user_id}/role",
    response_model=StandardResponse[AdminUserSummary],
    summary="Update user role",
    description=(
        "Change a user's role between **volunteer** and **organizer**. "
        "Admin roles cannot be granted or revoked through this endpoint."
    ),
)
async def update_user_role(
    user_id: str,
    payload: UserRoleUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminUserSummary]:
    """Change role: volunteer ↔ organizer only. Returns 409 for invalid transitions."""
    user = await AdminUserService.update_role(
        db, admin_id=current_admin.id, user_id=user_id, new_role=payload.role
    )
    return StandardResponse(
        success=True,
        data=AdminUserSummary.model_validate(user),
        message=f"User role changed to '{payload.role}' successfully.",
    )


@router.delete(
    "/users/{user_id}",
    response_model=StandardResponse[None],
    summary="Soft delete user",
    description=(
        "Soft-deletes a user: sets `is_active=False` and `deleted_at=now`. "
        "The database record and all associated audit logs are preserved. "
        "Deleted users cannot log in. "
        "**Cannot** delete yourself or another admin."
    ),
)
async def delete_user(
    user_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Soft-delete a user (admin only). Returns 409 for invalid operations."""
    await AdminUserService.soft_delete(db, admin_id=current_admin.id, user_id=user_id)
    return StandardResponse(
        success=True,
        data=None,
        message="User has been soft-deleted successfully.",
    )


# ── Protected: Admin Event Management (Phase 9.3) ─────────────────────────────

@router.get(
    "/events",
    response_model=PaginatedResponse[AdminEventSummary],
    summary="List all events",
    description=(
        "Returns a paginated list of all events. Supports search by title, organizer, or location, "
        "filtering by status / category / featured / upcoming / past, and sorting. "
        "Soft-deleted events are excluded by default."
    ),
)
async def list_events(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(default=None, description="Search by event title"),
    organizer_search: str | None = Query(
        default=None, description="Search by organizer name or email"
    ),
    location_search: str | None = Query(
        default=None, description="Search by event location name"
    ),
    status: str | None = Query(
        default=None,
        description="Filter by status: draft | published | approved | rejected | cancelled | archived",
    ),
    category: str | None = Query(default=None, description="Filter by category"),
    is_featured: bool | None = Query(default=None, description="Filter by featured status"),
    upcoming_only: bool = Query(default=False, description="Show only upcoming events"),
    past_only: bool = Query(default=False, description="Show only past events"),
    include_deleted: bool = Query(default=False, description="Include soft-deleted events"),
    sort_by: str = Query(
        default="created_at",
        description="Sort field: created_at | event_date | title",
    ),
    sort_dir: str = Query(default="desc", description="Sort direction: asc | desc"),
) -> PaginatedResponse[AdminEventSummary]:
    """List events with pagination, search, filter, and sort."""
    rows, total = await AdminEventService.list_events(
        db,
        page=page,
        page_size=page_size,
        search=search,
        organizer_search=organizer_search,
        location_search=location_search,
        status=status,
        category=category,
        is_featured=is_featured,
        upcoming_only=upcoming_only,
        past_only=past_only,
        include_deleted=include_deleted,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[AdminEventSummary(**row) for row in rows],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get(
    "/events/{event_id}",
    response_model=StandardResponse[AdminEventDetail],
    summary="Get event detail",
    description=(
        "Returns the complete profile of an event including organizer info, "
        "application count, accepted volunteers, pending volunteers, and certificate count. "
        "Also creates an audit log entry for the view action."
    ),
)
async def get_event(
    event_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminEventDetail]:
    """Get full event detail (admin only). Returns 404 if not found."""
    detail = await AdminEventService.get_event(db, admin_id=current_admin.id, event_id=event_id)
    return StandardResponse(
        success=True,
        data=AdminEventDetail(**detail),
    )


@router.patch(
    "/events/{event_id}/status",
    response_model=StandardResponse[AdminEventSummary],
    summary="Update event status",
    description=(
        "Change an event's status. Allowed transitions:\n"
        "- `draft` → approved | rejected | cancelled\n"
        "- `published` → approved | rejected | cancelled\n"
        "- `approved` → rejected | cancelled | archived\n"
        "- `rejected` → approved | archived\n"
        "- `cancelled` → archived\n"
        "- `archived` → **(terminal — no transitions)**\n"
    ),
)
async def update_event_status(
    event_id: str,
    payload: EventStatusUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminEventSummary]:
    """Update event status. Returns 409 for invalid transitions."""
    event = await AdminEventService.update_status(
        db, admin_id=current_admin.id, event_id=event_id, new_status=payload.status
    )
    counts = await AdminEventService._get_event_counts(db, event.id)
    row = AdminEventService._build_summary(event, counts)
    return StandardResponse(
        success=True,
        data=AdminEventSummary(**row),
        message=f"Event status changed to '{payload.status}' successfully.",
    )


@router.patch(
    "/events/{event_id}/feature",
    response_model=StandardResponse[AdminEventSummary],
    summary="Feature / unfeature event",
    description="Set or clear the **featured** flag on an event.",
)
async def update_event_feature(
    event_id: str,
    payload: EventFeatureUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminEventSummary]:
    """Feature or unfeature an event. Returns 409 if event is soft-deleted."""
    event = await AdminEventService.update_feature(
        db, admin_id=current_admin.id, event_id=event_id, is_featured=payload.is_featured
    )
    counts = await AdminEventService._get_event_counts(db, event.id)
    row = AdminEventService._build_summary(event, counts)
    return StandardResponse(
        success=True,
        data=AdminEventSummary(**row),
        message=f"Event {'featured' if payload.is_featured else 'unfeatured'} successfully.",
    )


@router.delete(
    "/events/{event_id}",
    response_model=StandardResponse[None],
    summary="Soft delete event",
    description=(
        "Soft-deletes an event: sets `deleted_at=now`. "
        "Database record, applications, and audit logs are all preserved. "
        "Soft-deleted events are hidden from public listings."
    ),
)
async def delete_event(
    event_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Soft-delete an event (admin only). Returns 409 if already deleted."""
    await AdminEventService.soft_delete(db, admin_id=current_admin.id, event_id=event_id)
    return StandardResponse(
        success=True,
        data=None,
        message="Event has been soft-deleted successfully.",
    )


# ── Protected: Admin Organizer Management (Phase 9.4) ──────────────────────────

@router.get(
    "/organizers",
    response_model=PaginatedResponse[AdminOrganizerSummary],
    summary="List all organizers",
    description=(
        "Returns a paginated list of all organizers. Supports search by organization name/contact/email, "
        "filtering by verification status / active status / suspension status, and sorting. "
        "Soft-deleted organizers are excluded by default."
    ),
)
async def list_organizers(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(
        default=None, description="Search by organization name, contact person, or email"
    ),
    is_verified: bool | None = Query(default=None, description="Filter by verification status"),
    is_active: bool | None = Query(default=None, description="Filter by active status"),
    is_suspended: bool | None = Query(default=None, description="Filter by suspension status"),
    include_deleted: bool = Query(default=False, description="Include soft-deleted organizers"),
    sort_by: str = Query(
        default="created_at",
        description="Sort field: created_at | full_name | organization_name",
    ),
    sort_dir: str = Query(default="desc", description="Sort direction: asc | desc"),
) -> PaginatedResponse[AdminOrganizerSummary]:
    """List organizers with pagination, search, filter, and sort."""
    rows, total = await AdminOrganizerService.list_organizers(
        db,
        page=page,
        page_size=page_size,
        search=search,
        is_verified=is_verified,
        is_active=is_active,
        is_suspended=is_suspended,
        include_deleted=include_deleted,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[AdminOrganizerSummary(**row) for row in rows],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get(
    "/organizers/{organizer_id}",
    response_model=StandardResponse[AdminOrganizerDetail],
    summary="Get organizer detail",
    description=(
        "Returns the complete profile of an organizer including total events, active events, "
        "completed events, total volunteers served, and verification status. "
        "Also creates an audit log entry for the view action."
    ),
)
async def get_organizer(
    organizer_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminOrganizerDetail]:
    """Get full organizer detail (admin only). Returns 404 if not found."""
    detail = await AdminOrganizerService.get_organizer(
        db, admin_id=current_admin.id, organizer_id=organizer_id
    )
    return StandardResponse(
        success=True,
        data=AdminOrganizerDetail(**detail),
    )


@router.patch(
    "/organizers/{organizer_id}/verify",
    response_model=StandardResponse[AdminOrganizerSummary],
    summary="Verify / unverify organizer",
    description="Set or remove the **is_verified** status of an organizer account.",
)
async def update_organizer_verification(
    organizer_id: str,
    payload: OrganizerVerifyUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminOrganizerSummary]:
    """Verify or remove verification for an organizer."""
    await AdminOrganizerService.update_verification(
        db, admin_id=current_admin.id, organizer_id=organizer_id, is_verified=payload.is_verified
    )
    detail = await AdminOrganizerService.get_organizer(
        db, admin_id=current_admin.id, organizer_id=organizer_id
    )
    return StandardResponse(
        success=True,
        data=AdminOrganizerSummary(**detail),
        message=f"Organizer verification {'granted' if payload.is_verified else 'removed'} successfully.",
    )


@router.patch(
    "/organizers/{organizer_id}/status",
    response_model=StandardResponse[AdminOrganizerSummary],
    summary="Update organizer status (activate / suspend / reactivate)",
    description=(
        "Change organizer account status:\n"
        "- `suspend`: sets `is_active=False` and `is_suspended=True` (blocks login and event actions)\n"
        "- `activate` / `reactivate`: sets `is_active=True` and `is_suspended=False`\n"
    ),
)
async def update_organizer_status(
    organizer_id: str,
    payload: OrganizerStatusUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminOrganizerSummary]:
    """Activate, suspend, or reactivate an organizer account."""
    await AdminOrganizerService.update_status(
        db, admin_id=current_admin.id, organizer_id=organizer_id, status_action=payload.status
    )
    detail = await AdminOrganizerService.get_organizer(
        db, admin_id=current_admin.id, organizer_id=organizer_id
    )
    return StandardResponse(
        success=True,
        data=AdminOrganizerSummary(**detail),
        message=f"Organizer status updated ({payload.status}) successfully.",
    )


@router.delete(
    "/organizers/{organizer_id}",
    response_model=StandardResponse[None],
    summary="Soft delete organizer",
    description=(
        "Soft-deletes an organizer account: sets `deleted_at=now` and `is_active=False`. "
        "Events, applications, certificates, and audit logs are preserved."
    ),
)
async def delete_organizer(
    organizer_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Soft-delete an organizer (admin only). Returns 409 if already deleted."""
    await AdminOrganizerService.soft_delete(db, admin_id=current_admin.id, organizer_id=organizer_id)
    return StandardResponse(
        success=True,
        data=None,
        message="Organizer has been soft-deleted successfully.",
    )


# ── Protected: Admin Volunteer Management (Phase 9.5) ──────────────────────────

@router.get(
    "/volunteers",
    response_model=PaginatedResponse[AdminVolunteerSummary],
    summary="List all volunteers",
    description=(
        "Returns a paginated list of all volunteers. Supports search by name or email, "
        "filtering by active status / verification status / deleted status, and sorting. "
        "Soft-deleted volunteers are excluded by default unless include_deleted=True."
    ),
)
async def list_volunteers(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(
        default=None, description="Search by volunteer name or email"
    ),
    is_verified: bool | None = Query(default=None, description="Filter by verification status"),
    is_active: bool | None = Query(default=None, description="Filter by active status"),
    is_suspended: bool | None = Query(default=None, description="Filter by suspension status"),
    include_deleted: bool = Query(default=False, description="Include soft-deleted volunteers"),
    sort_by: str = Query(
        default="created_at",
        description="Sort field: created_at | full_name | name | last_login",
    ),
    sort_dir: str = Query(default="desc", description="Sort direction: asc | desc"),
) -> PaginatedResponse[AdminVolunteerSummary]:
    """List volunteers with pagination, search, filter, and sort."""
    rows, total = await AdminVolunteerService.list_volunteers(
        db,
        page=page,
        page_size=page_size,
        search=search,
        is_verified=is_verified,
        is_active=is_active,
        is_suspended=is_suspended,
        include_deleted=include_deleted,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[AdminVolunteerSummary(**row) for row in rows],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get(
    "/volunteers/{volunteer_id}",
    response_model=StandardResponse[AdminVolunteerDetail],
    summary="Get volunteer detail",
    description=(
        "Returns the complete profile of a volunteer including total applications, "
        "accepted applications, rejected applications, completed events, and certificates earned. "
        "Also creates an audit log entry for the view action."
    ),
)
async def get_volunteer(
    volunteer_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminVolunteerDetail]:
    """Get full volunteer detail (admin only). Returns 404 if not found."""
    detail = await AdminVolunteerService.get_volunteer(
        db, admin_id=current_admin.id, volunteer_id=volunteer_id
    )
    return StandardResponse(
        success=True,
        data=AdminVolunteerDetail(**detail),
    )


@router.patch(
    "/volunteers/{volunteer_id}/status",
    response_model=StandardResponse[AdminVolunteerSummary],
    summary="Update volunteer status (activate / suspend / reactivate)",
    description=(
        "Change volunteer account status:\n"
        "- `suspend`: sets `is_active=False` and `is_suspended=True` (blocks login and protected actions)\n"
        "- `activate` / `reactivate`: sets `is_active=True` and `is_suspended=False`\n"
    ),
)
async def update_volunteer_status(
    volunteer_id: str,
    payload: VolunteerStatusUpdate,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminVolunteerSummary]:
    """Activate, suspend, or reactivate a volunteer account."""
    await AdminVolunteerService.update_status(
        db, admin_id=current_admin.id, volunteer_id=volunteer_id, status_action=payload.status
    )
    detail = await AdminVolunteerService.get_volunteer(
        db, admin_id=current_admin.id, volunteer_id=volunteer_id
    )
    return StandardResponse(
        success=True,
        data=AdminVolunteerSummary(**detail),
        message=f"Volunteer status updated ({payload.status}) successfully.",
    )


@router.delete(
    "/volunteers/{volunteer_id}",
    response_model=StandardResponse[None],
    summary="Soft delete volunteer",
    description=(
        "Soft-deletes a volunteer account: sets `deleted_at=now` and `is_active=False`. "
        "Applications, certificates, and audit logs are preserved."
    ),
)
async def delete_volunteer(
    volunteer_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[None]:
    """Soft-delete a volunteer (admin only). Returns 409 if already deleted."""
    await AdminVolunteerService.soft_delete(db, admin_id=current_admin.id, volunteer_id=volunteer_id)
    return StandardResponse(
        success=True,
        data=None,
        message="Volunteer has been soft-deleted successfully.",
    )


# ── Protected: Admin Reports & Export (Phase 9.7) ─────────────────────────────

@router.get(
    "/reports/users",
    summary="Export Users report (CSV or Excel)",
    description=(
        "Exports filtered user records as a downloadable CSV or Excel spreadsheet.\n"
        "Supports filtering by role, is_active, is_verified, start_date, and end_date.\n"
        "Creates an audit log entry for the export action."
    ),
    response_class=StreamingResponse,
)
async def export_users_report(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    format: Literal["csv", "excel"] = Query(default="csv", description="File format: csv or excel"),
    role: str | None = Query(default=None, description="Filter by role (volunteer, organizer, admin)"),
    is_active: bool | None = Query(default=None, description="Filter by active status"),
    is_verified: bool | None = Query(default=None, description="Filter by verified status"),
    start_date: datetime | None = Query(default=None, description="Filter created_at >= start_date"),
    end_date: datetime | None = Query(default=None, description="Filter created_at <= end_date"),
) -> StreamingResponse:
    """Export filtered users report in CSV or Excel format."""
    content, filename, media_type = await AdminReportsService.export_users(
        db,
        admin_id=current_admin.id,
        export_format=format,
        role=role,
        is_active=is_active,
        is_verified=is_verified,
        start_date=start_date,
        end_date=end_date,
    )
    return StreamingResponse(
        content=iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/reports/events",
    summary="Export Events report (CSV or Excel)",
    description=(
        "Exports filtered event records as a downloadable CSV or Excel spreadsheet.\n"
        "Includes organizer detail, total applications, and accepted volunteer counts.\n"
        "Supports filtering by status, category, start_date, and end_date.\n"
        "Creates an audit log entry for the export action."
    ),
    response_class=StreamingResponse,
)
async def export_events_report(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    format: Literal["csv", "excel"] = Query(default="csv", description="File format: csv or excel"),
    status: str | None = Query(default=None, description="Filter by status (draft, published, etc.)"),
    category: str | None = Query(default=None, description="Filter by event category"),
    start_date: datetime | None = Query(default=None, description="Filter created_at >= start_date"),
    end_date: datetime | None = Query(default=None, description="Filter created_at <= end_date"),
) -> StreamingResponse:
    """Export filtered events report in CSV or Excel format."""
    content, filename, media_type = await AdminReportsService.export_events(
        db,
        admin_id=current_admin.id,
        export_format=format,
        status=status,
        category=category,
        start_date=start_date,
        end_date=end_date,
    )
    return StreamingResponse(
        content=iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/reports/applications",
    summary="Export Applications report (CSV or Excel)",
    description=(
        "Exports filtered application records as a downloadable CSV or Excel spreadsheet.\n"
        "Includes volunteer name/email, event title, organizer name, role, and application status.\n"
        "Supports filtering by status, event_id, start_date, and end_date.\n"
        "Creates an audit log entry for the export action."
    ),
    response_class=StreamingResponse,
)
async def export_applications_report(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    format: Literal["csv", "excel"] = Query(default="csv", description="File format: csv or excel"),
    status: str | None = Query(default=None, description="Filter by status (pending, accepted, rejected)"),
    event_id: str | None = Query(default=None, description="Filter by event ID"),
    start_date: datetime | None = Query(default=None, description="Filter created_at >= start_date"),
    end_date: datetime | None = Query(default=None, description="Filter created_at <= end_date"),
) -> StreamingResponse:
    """Export filtered applications report in CSV or Excel format."""
    content, filename, media_type = await AdminReportsService.export_applications(
        db,
        admin_id=current_admin.id,
        export_format=format,
        status=status,
        event_id=event_id,
        start_date=start_date,
        end_date=end_date,
    )
    return StreamingResponse(
        content=iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/reports/certificates",
    summary="Export Certificates report (CSV or Excel)",
    description=(
        "Exports certificate records as a downloadable CSV or Excel spreadsheet.\n"
        "Includes certificate number, volunteer info, event info, and issue date.\n"
        "Supports filtering by start_date and end_date.\n"
        "Creates an audit log entry for the export action."
    ),
    response_class=StreamingResponse,
)
async def export_certificates_report(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    format: Literal["csv", "excel"] = Query(default="csv", description="File format: csv or excel"),
    start_date: datetime | None = Query(default=None, description="Filter issued_at >= start_date"),
    end_date: datetime | None = Query(default=None, description="Filter issued_at <= end_date"),
) -> StreamingResponse:
    """Export certificates report in CSV or Excel format."""
    content, filename, media_type = await AdminReportsService.export_certificates(
        db,
        admin_id=current_admin.id,
        export_format=format,
        start_date=start_date,
        end_date=end_date,
    )
    return StreamingResponse(
        content=iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/reports/summary",
    response_model=StandardResponse[ReportSummary],
    summary="Platform aggregate report summary",
    description="Returns aggregate counts for users, events, applications, and certificates in JSON format.",
)
async def get_reports_summary(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[ReportSummary]:
    """Return JSON report summary for platform overview."""
    summary_data = await AdminReportsService.get_reports_summary(db, admin_id=current_admin.id)
    return StandardResponse(
        success=True,
        data=ReportSummary(**summary_data),
    )


# ── Protected: Admin Audit Logs & Activity Timeline (Phase 9.8) ────────────────

@router.get(
    "/audit-logs",
    response_model=PaginatedResponse[AdminAuditLogSummary],
    summary="List admin audit logs",
    description=(
        "Returns a paginated list of audit logs.\n"
        "Supports search by admin name, user name, email, or event title.\n"
        "Supports filtering by action, resource_type, admin_id, start_date, end_date.\n"
        "Supports sorting by newest (desc) or oldest (asc)."
    ),
)
async def list_audit_logs(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(default=None, description="Search admin name, email, user name, event title"),
    action: str | None = Query(default=None, description="Filter by action name"),
    resource_type: str | None = Query(default=None, description="Filter by resource type (user, event, report, etc.)"),
    admin_id: str | None = Query(default=None, description="Filter by admin ID"),
    start_date: datetime | None = Query(default=None, description="Filter created_at >= start_date"),
    end_date: datetime | None = Query(default=None, description="Filter created_at <= end_date"),
    sort_dir: Literal["desc", "asc"] = Query(default="desc", description="Sort order: desc (newest) or asc (oldest)"),
) -> PaginatedResponse[AdminAuditLogSummary]:
    """List audit logs with search, filtering, pagination, and sorting."""
    rows, total = await AdminAuditService.get_audit_logs(
        db,
        page=page,
        page_size=page_size,
        search=search,
        action=action,
        resource_type=resource_type,
        admin_id=admin_id,
        start_date=start_date,
        end_date=end_date,
        sort_dir=sort_dir,
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[AdminAuditLogSummary(**row) for row in rows],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


@router.get(
    "/audit-logs/export",
    summary="Export audit logs (CSV or Excel)",
    description=(
        "Exports filtered audit log records as a downloadable CSV or Excel file.\n"
        "Same search and filter parameters apply as the list endpoint."
    ),
    response_class=StreamingResponse,
)
async def export_audit_logs_report(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    format: Literal["csv", "excel"] = Query(default="csv", description="File format: csv or excel"),
    search: str | None = Query(default=None, description="Search query"),
    action: str | None = Query(default=None, description="Filter by action"),
    resource_type: str | None = Query(default=None, description="Filter by resource type"),
    admin_id: str | None = Query(default=None, description="Filter by admin ID"),
    start_date: datetime | None = Query(default=None, description="Filter created_at >= start_date"),
    end_date: datetime | None = Query(default=None, description="Filter created_at <= end_date"),
) -> StreamingResponse:
    """Export audit logs to CSV or Excel spreadsheet."""
    content, filename, media_type = await AdminAuditService.export_audit_logs(
        db,
        admin_id=current_admin.id,
        export_format=format,
        search=search,
        action=action,
        resource_type=resource_type,
        target_admin_id=admin_id,
        start_date=start_date,
        end_date=end_date,
    )
    return StreamingResponse(
        content=iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/audit-logs/{log_id}",
    response_model=StandardResponse[AdminAuditLogDetail],
    summary="Get single audit log entry detail",
    description="Returns full audit log entry details including populated admin, target user, target event, and metadata.",
)
async def get_audit_log_detail(
    log_id: str,
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[AdminAuditLogDetail]:
    """Get single audit log entry by ID (returns 404 if not found)."""
    detail = await AdminAuditService.get_audit_log_by_id(db, log_id=log_id)
    return StandardResponse(
        success=True,
        data=AdminAuditLogDetail(**detail),
    )


@router.get(
    "/activity",
    response_model=PaginatedResponse[ActivityTimelineItem],
    summary="Get platform activity timeline",
    description="Returns chronological platform activity timeline (newest first). Supports pagination.",
)
async def get_activity_timeline(
    current_admin: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[ActivityTimelineItem]:
    """Return platform activity timeline (paginated)."""
    items, total = await AdminAuditService.get_activity_timeline(
        db, page=page, page_size=page_size
    )
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        success=True,
        data=[ActivityTimelineItem(**item) for item in items],
        meta=PaginatedMeta(
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1,
        ),
    )


# ── Volunteer ID Card (Admin) ──────────────────────────────────────────────────

@router.get(
    "/volunteers/{id}/id-card",
    response_model=StandardResponse[VolunteerIDCardData],
    status_code=status.HTTP_200_OK,
    summary="Get Volunteer Digital ID Card (Admin)",
    description="Admin endpoint to view a selected volunteer's digital ID card.",
)
async def get_admin_volunteer_id_card(
    id: str,
    admin_user: Annotated[User, Depends(require_admin)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> StandardResponse[VolunteerIDCardData]:
    """Fetch digital ID card for a volunteer by user ID."""
    from app.schemas.volunteer_id_card import VolunteerIDCardData
    from app.services.volunteer_id_card import VolunteerIDCardService

    stmt = select(User).where(User.id == id, User.role == "volunteer", User.deleted_at.is_(None))
    res = await db.execute(stmt)
    volunteer = res.scalar_one_or_none()
    if not volunteer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Volunteer not found.",
        )
    card_data = await VolunteerIDCardService.get_volunteer_id_card(db, volunteer)
    return StandardResponse(
        success=True,
        data=card_data,
        message="Volunteer ID card fetched successfully.",
    )





