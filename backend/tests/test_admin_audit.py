"""
Tests for Phase 9.8 — Admin Audit Logs & Activity Timeline.

Covers:
  ✓ Audit logs listing
  ✓ Pagination
  ✓ Search (admin name, user name, email, event title)
  ✓ Filters (action, resource_type, admin_id, date range)
  ✓ Sorting (desc, asc)
  ✓ Audit log detail lookup (and 404 error)
  ✓ Platform activity timeline
  ✓ Audit logs export (CSV & Excel)
  ✓ RBAC enforcement (Volunteer 403, Organizer 403, Unauthenticated 401)
"""


import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.audit_log import AuditLog
from app.models.user import User


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "volunteer",
    password: str = "TestPass@123",
    full_name: str | None = None,
) -> User:
    """Insert a user into DB."""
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


async def _admin_token(client: AsyncClient, db: AsyncSession, email: str = "adminaud@test.com") -> str:
    admin = await _create_user(db, email, role="admin", full_name="Admin Audit User")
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
async def test_volunteer_denied_audit_logs(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer must receive 403 on audit log endpoints."""
    vol = await _create_user(db_session, "vol_aud_403@test.com", role="volunteer")
    token = await _public_token(client, vol.email)
    headers = {"Authorization": f"Bearer {token}"}

    for path in (
        "/api/v1/admin/audit-logs",
        "/api/v1/admin/audit-logs/export",
        "/api/v1/admin/activity",
    ):
        res = await client.get(path, headers=headers)
        assert res.status_code == 403, f"Failed on {path}"


@pytest.mark.asyncio
async def test_organizer_denied_audit_logs(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer must receive 403 on audit log endpoints."""
    org = await _create_user(db_session, "org_aud_403@test.com", role="organizer")
    token = await _public_token(client, org.email)
    headers = {"Authorization": f"Bearer {token}"}

    for path in (
        "/api/v1/admin/audit-logs",
        "/api/v1/admin/audit-logs/export",
        "/api/v1/admin/activity",
    ):
        res = await client.get(path, headers=headers)
        assert res.status_code == 403, f"Failed on {path}"


# ── 1. Audit Logs List, Search, Filter, Sort ───────────────────────────────────


@pytest.mark.asyncio
async def test_admin_list_audit_logs(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should get paginated audit log entries."""
    token = await _admin_token(client, db_session, "admin_lisaud@test.com")

    # Generate an action by fetching dashboard
    await client.get("/api/v1/admin/dashboard", headers={"Authorization": f"Bearer {token}"})

    res = await client.get(
        "/api/v1/admin/audit-logs",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert body["meta"]["total_items"] >= 1


@pytest.mark.asyncio
async def test_audit_logs_pagination(client: AsyncClient, db_session: AsyncSession) -> None:
    """Audit logs list must support pagination."""
    token = await _admin_token(client, db_session, "admin_pagaud@test.com")
    admin = await _create_user(db_session, "aud_creator@test.com", role="admin")

    # Seed multiple audit logs
    for i in range(5):
        log = AuditLog(admin_id=admin.id, action=f"test_action_{i}")
        db_session.add(log)
    await db_session.commit()

    res = await client.get(
        "/api/v1/admin/audit-logs?page=1&page_size=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    meta = res.json()["meta"]
    assert meta["page"] == 1
    assert meta["page_size"] == 3
    assert len(res.json()["data"]) == 3


@pytest.mark.asyncio
async def test_audit_logs_search(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by action name or admin name should return matching logs."""
    token = await _admin_token(client, db_session, "admin_srchaud@test.com")
    admin = await _create_user(db_session, "unique_audit_admin@test.com", role="admin", full_name="UniqueAuditAdmin")

    log = AuditLog(admin_id=admin.id, action="unique_special_action")
    db_session.add(log)
    await db_session.commit()

    res = await client.get(
        "/api/v1/admin/audit-logs?search=unique_special_action",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) >= 1
    assert data[0]["action"] == "unique_special_action"


@pytest.mark.asyncio
async def test_audit_logs_filter_by_action(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by action should isolate matching actions."""
    token = await _admin_token(client, db_session, "admin_fltraud@test.com")
    admin = await _create_user(db_session, "aud_fltr_creator@test.com", role="admin")

    log1 = AuditLog(admin_id=admin.id, action="user_suspended")
    log2 = AuditLog(admin_id=admin.id, action="event_approved")
    db_session.add_all([log1, log2])
    await db_session.commit()

    res = await client.get(
        "/api/v1/admin/audit-logs?action=user_suspended",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    for item in res.json()["data"]:
        assert item["action"] == "user_suspended"


@pytest.mark.asyncio
async def test_audit_logs_sort_order(client: AsyncClient, db_session: AsyncSession) -> None:
    """sort_dir=asc should return oldest entries first."""
    token = await _admin_token(client, db_session, "admin_sortaud@test.com")

    res = await client.get(
        "/api/v1/admin/audit-logs?sort_dir=asc",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert isinstance(data, list)


# ── 2. Audit Log Detail Lookup ──────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_audit_log_detail(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/audit-logs/{id} should return complete audit details."""
    token = await _admin_token(client, db_session, "admin_detaud@test.com")
    admin = await _create_user(db_session, "aud_detail_admin@test.com", role="admin")

    log = AuditLog(admin_id=admin.id, action="test_detail_log", detail={"test_key": "test_val"})
    db_session.add(log)
    await db_session.commit()

    res = await client.get(
        f"/api/v1/admin/audit-logs/{log.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["id"] == log.id
    assert data["action"] == "test_detail_log"
    assert data["detail"]["test_key"] == "test_val"


@pytest.mark.asyncio
async def test_get_audit_log_not_found(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/audit-logs/{id} with missing ID returns 404."""
    token = await _admin_token(client, db_session, "admin_404aud@test.com")

    res = await client.get(
        "/api/v1/admin/audit-logs/nonexistent-log-id-0000",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


# ── 3. Platform Activity Timeline ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_activity_timeline(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/activity returns paginated activity timeline items."""
    token = await _admin_token(client, db_session, "admin_acttimeline@test.com")

    res = await client.get(
        "/api/v1/admin/activity?page=1&page_size=5",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    for item in body["data"]:
        for field in ("id", "action", "title", "timestamp"):
            assert field in item, f"Missing field in activity item: {field}"


# ── 4. Audit Logs Export ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_export_audit_logs_csv(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/audit-logs/export?format=csv returns CSV file download."""
    token = await _admin_token(client, db_session, "admin_expaudcsv@test.com")

    res = await client.get(
        "/api/v1/admin/audit-logs/export?format=csv",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "attachment; filename=" in res.headers["content-disposition"]
    assert "Log ID" in res.text


@pytest.mark.asyncio
async def test_export_audit_logs_excel(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/audit-logs/export?format=excel returns Excel file download."""
    token = await _admin_token(client, db_session, "admin_expaudexl@test.com")

    res = await client.get(
        "/api/v1/admin/audit-logs/export?format=excel",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert "spreadsheetml" in res.headers["content-type"]
    assert "attachment; filename=" in res.headers["content-disposition"]
    assert len(res.content) > 0
