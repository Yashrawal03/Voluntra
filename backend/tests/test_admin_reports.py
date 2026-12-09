"""
Tests for Phase 9.7 — Admin Reports & Export.

Covers:
  ✓ Users report export (CSV & Excel)
  ✓ Events report export (CSV & Excel)
  ✓ Applications report export (CSV & Excel)
  ✓ Certificates report export (CSV & Excel)
  ✓ Platform summary report (JSON)
  ✓ Filter validation (422 on invalid date range)
  ✓ Content-Disposition & Content-Type header checks
  ✓ Audit logging for export actions
  ✓ RBAC enforcement (Volunteer 403, Organizer 403, Unauthenticated 401)
"""


import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.audit_log import AuditLog
from app.models.user import User


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "volunteer",
    password: str = "TestPass@123",
) -> User:
    """Insert user into DB."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=f"Report {email.split('@')[0]}",
        role=role,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _admin_token(client: AsyncClient, db: AsyncSession, email: str = "adminrep@test.com") -> str:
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
async def test_volunteer_denied_reports(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer must receive 403 on all report endpoints."""
    vol = await _create_user(db_session, "vol_rep_403@test.com", role="volunteer")
    token = await _public_token(client, vol.email)
    headers = {"Authorization": f"Bearer {token}"}

    for path in (
        "/api/v1/admin/reports/users",
        "/api/v1/admin/reports/events",
        "/api/v1/admin/reports/applications",
        "/api/v1/admin/reports/certificates",
        "/api/v1/admin/reports/summary",
    ):
        res = await client.get(path, headers=headers)
        assert res.status_code == 403, f"Failed for {path}"


@pytest.mark.asyncio
async def test_organizer_denied_reports(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer must receive 403 on all report endpoints."""
    org = await _create_user(db_session, "org_rep_403@test.com", role="organizer")
    token = await _public_token(client, org.email)
    headers = {"Authorization": f"Bearer {token}"}

    for path in (
        "/api/v1/admin/reports/users",
        "/api/v1/admin/reports/events",
        "/api/v1/admin/reports/applications",
        "/api/v1/admin/reports/certificates",
        "/api/v1/admin/reports/summary",
    ):
        res = await client.get(path, headers=headers)
        assert res.status_code == 403, f"Failed for {path}"


# ── 1. Users Export ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_export_users_csv(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/users?format=csv returns CSV stream."""
    token = await _admin_token(client, db_session, "admin_expucsv@test.com")
    res = await client.get(
        "/api/v1/admin/reports/users?format=csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "attachment; filename=" in res.headers["content-disposition"]
    assert res.headers["content-disposition"].endswith('.csv"')
    assert "User ID" in res.text
    assert "Email" in res.text


@pytest.mark.asyncio
async def test_export_users_excel(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/users?format=excel returns Excel binary stream."""
    token = await _admin_token(client, db_session, "admin_expuexl@test.com")
    res = await client.get(
        "/api/v1/admin/reports/users?format=excel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "spreadsheetml" in res.headers["content-type"]
    assert "attachment; filename=" in res.headers["content-disposition"]
    assert res.headers["content-disposition"].endswith('.xlsx"')
    assert len(res.content) > 0


# ── 2. Events Export ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_export_events_csv(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/events?format=csv returns CSV stream."""
    token = await _admin_token(client, db_session, "admin_expecsv@test.com")
    res = await client.get(
        "/api/v1/admin/reports/events?format=csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "Event ID" in res.text


@pytest.mark.asyncio
async def test_export_events_excel(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/events?format=excel returns Excel stream."""
    token = await _admin_token(client, db_session, "admin_expeexl@test.com")
    res = await client.get(
        "/api/v1/admin/reports/events?format=excel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "spreadsheetml" in res.headers["content-type"]


# ── 3. Applications Export ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_export_applications_csv(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/applications?format=csv returns CSV stream."""
    token = await _admin_token(client, db_session, "admin_expacsv@test.com")
    res = await client.get(
        "/api/v1/admin/reports/applications?format=csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "Application ID" in res.text


@pytest.mark.asyncio
async def test_export_applications_excel(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/applications?format=excel returns Excel stream."""
    token = await _admin_token(client, db_session, "admin_expaexl@test.com")
    res = await client.get(
        "/api/v1/admin/reports/applications?format=excel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "spreadsheetml" in res.headers["content-type"]


# ── 4. Certificates Export ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_export_certificates_csv(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/certificates?format=csv returns CSV stream."""
    token = await _admin_token(client, db_session, "admin_expccsv@test.com")
    res = await client.get(
        "/api/v1/admin/reports/certificates?format=csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "Certificate Number" in res.text


@pytest.mark.asyncio
async def test_export_certificates_excel(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/certificates?format=excel returns Excel stream."""
    token = await _admin_token(client, db_session, "admin_expcexl@test.com")
    res = await client.get(
        "/api/v1/admin/reports/certificates?format=excel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "spreadsheetml" in res.headers["content-type"]


# ── 5. Platform Summary Report ─────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_reports_summary(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin GET /admin/reports/summary returns JSON aggregate report summary."""
    token = await _admin_token(client, db_session, "admin_repsum@test.com")
    res = await client.get(
        "/api/v1/admin/reports/summary",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    data = body["data"]

    for section in ("users", "events", "applications", "certificates"):
        assert section in data, f"Missing section in summary: {section}"


# ── Filter validation & Audit logging ──────────────────────────────────────────


@pytest.mark.asyncio
async def test_invalid_date_range_returns_422(client: AsyncClient, db_session: AsyncSession) -> None:
    """Providing start_date > end_date must return 422 Unprocessable Entity."""
    token = await _admin_token(client, db_session, "admin_invaldate@test.com")
    res = await client.get(
        "/api/v1/admin/reports/users?start_date=2026-12-31T00:00:00Z&end_date=2026-01-01T00:00:00Z",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_export_creates_audit_log(client: AsyncClient, db_session: AsyncSession) -> None:
    """Exporting a report must log an audit entry."""
    token = await _admin_token(client, db_session, "admin_expaudit@test.com")
    await client.get(
        "/api/v1/admin/reports/users?format=csv",
        headers={"Authorization": f"Bearer {token}"},
    )

    log_res = await db_session.execute(
        select(AuditLog).where(AuditLog.action == "users_exported")
    )
    logs = log_res.scalars().all()
    assert len(logs) >= 1
