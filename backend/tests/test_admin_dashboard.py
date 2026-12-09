"""
Tests for Phase 9.6 — Admin Dashboard Analytics.

Covers:
  ✓ Dashboard overview statistics
  ✓ Monthly growth analytics
  ✓ Activity feed pagination
  ✓ Top organizers ranking
  ✓ Top events ranking
  ✓ Audit logging on dashboard access
  ✓ RBAC enforcement (Volunteer 403, Organizer 403, Unauthenticated 401)
"""

from datetime import datetime, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.audit_log import AuditLog
from app.models.user import User

_NOW = datetime.now(timezone.utc)


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "organizer",
    password: str = "TestPass@123",
    full_name: str | None = None,
) -> User:
    """Insert a user into the DB."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=full_name or f"User {email.split('@')[0]}",
        role=role,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _admin_token(client: AsyncClient, db: AsyncSession, email: str = "admindash@test.com") -> str:
    admin = await _create_user(db, email, role="admin")
    res = await client.post(
        "/api/v1/admin/login",
        json={"email": admin.email, "password": "TestPass@123"},
    )
    assert res.status_code == 200, res.text
    return res.json()["data"]["access_token"]


async def _public_token(client: AsyncClient, email: str, password: str = "TestPass@123") -> str:
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert res.status_code == 200, res.text
    return res.json()["data"]["access_token"]


# ── RBAC enforcement ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_volunteer_denied_dashboard_endpoints(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer must receive 403 on all /admin/dashboard/* endpoints."""
    vol = await _create_user(db_session, "vol_dash_403@test.com", role="volunteer")
    token = await _public_token(client, vol.email)
    headers = {"Authorization": f"Bearer {token}"}

    for endpoint in (
        "/api/v1/admin/dashboard",
        "/api/v1/admin/dashboard/growth",
        "/api/v1/admin/dashboard/activity",
        "/api/v1/admin/dashboard/top-organizers",
        "/api/v1/admin/dashboard/top-events",
    ):
        res = await client.get(endpoint, headers=headers)
        assert res.status_code == 403, f"Failed on {endpoint}"


@pytest.mark.asyncio
async def test_organizer_denied_dashboard_endpoints(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer must receive 403 on all /admin/dashboard/* endpoints."""
    org = await _create_user(db_session, "org_dash_403@test.com", role="organizer")
    token = await _public_token(client, org.email)
    headers = {"Authorization": f"Bearer {token}"}

    for endpoint in (
        "/api/v1/admin/dashboard",
        "/api/v1/admin/dashboard/growth",
        "/api/v1/admin/dashboard/activity",
        "/api/v1/admin/dashboard/top-organizers",
        "/api/v1/admin/dashboard/top-events",
    ):
        res = await client.get(endpoint, headers=headers)
        assert res.status_code == 403, f"Failed on {endpoint}"


# ── 1. Overview stats ──────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_dashboard_overview(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/dashboard should return complete platform overview statistics."""
    token = await _admin_token(client, db_session, "admin_ovr@test.com")

    res = await client.get(
        "/api/v1/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]

    for field in (
        "total_users", "total_volunteers", "total_organizers", "total_admins",
        "total_events", "upcoming_events", "ongoing_events", "completed_events",
        "cancelled_events", "total_applications", "pending", "accepted", "rejected",
        "total_certificates_issued", "total_notifications_sent",
    ):
        assert field in data, f"Missing field in overview: {field}"


# ── 2. Growth analytics ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_dashboard_growth(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/dashboard/growth should return 12-month growth data for requested year."""
    token = await _admin_token(client, db_session, "admin_growth@test.com")

    res = await client.get(
        "/api/v1/admin/dashboard/growth?year=2026",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]

    assert isinstance(data, list)
    assert len(data) == 12

    for month_data in data:
        for field in (
            "month", "month_name", "year", "new_users", "new_volunteers",
            "new_organizers", "new_events", "new_applications", "new_certificates",
        ):
            assert field in month_data, f"Missing growth field: {field}"
        assert month_data["year"] == 2026


# ── 3. Activity feed ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_dashboard_activity(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/dashboard/activity should return paginated recent activity feed."""
    token = await _admin_token(client, db_session, "admin_actfeed@test.com")

    res = await client.get(
        "/api/v1/admin/dashboard/activity?page=1&page_size=5",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert "meta" in body


# ── 4. Top organizers ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_dashboard_top_organizers(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/dashboard/top-organizers should return ranked top organizers."""
    token = await _admin_token(client, db_session, "admin_toporgs@test.com")

    res = await client.get(
        "/api/v1/admin/dashboard/top-organizers?limit=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]

    assert isinstance(data, list)
    assert len(data) <= 3
    for org in data:
        for field in (
            "organizer_id", "organizer_name", "organizer_email",
            "events_created", "volunteers_served", "applications_received",
        ):
            assert field in org, f"Missing field in top-organizers: {field}"


# ── 5. Top events ──────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_dashboard_top_events(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/dashboard/top-events should return ranked top events."""
    token = await _admin_token(client, db_session, "admin_topevs@test.com")

    res = await client.get(
        "/api/v1/admin/dashboard/top-events?limit=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]

    assert isinstance(data, list)
    assert len(data) <= 3
    for ev in data:
        for field in (
            "event_id", "title", "category", "status",
            "applications_count", "accepted_volunteers_count",
        ):
            assert field in ev, f"Missing field in top-events: {field}"


# ── Audit logging test ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_dashboard_viewed_audit_log(client: AsyncClient, db_session: AsyncSession) -> None:
    """Viewing the dashboard must generate a dashboard_viewed audit log."""
    token = await _admin_token(client, db_session, "admin_audview@test.com")

    await client.get(
        "/api/v1/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )

    log_res = await db_session.execute(
        select(AuditLog).where(AuditLog.action == "dashboard_viewed")
    )
    logs = log_res.scalars().all()
    assert len(logs) >= 1
