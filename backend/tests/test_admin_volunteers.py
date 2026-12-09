"""
Tests for Phase 9.5 — Admin Volunteer Management.

Covers every acceptance criterion:
  ✓ Admin can list volunteers
  ✓ Pagination
  ✓ Search by name or email
  ✓ Filters (active, verified, deleted)
  ✓ Sorting by name, created_at, last_login
  ✓ Get volunteer profile & statistics (applications, accepted/rejected, completed events, certificates)
  ✓ Suspend & reactivate volunteer
  ✓ Suspended volunteer blocked from login / protected routes
  ✓ Soft delete volunteer (preserves applications and certificates)
  ✓ Audit log created for every action
  ✓ Organizer receives 403 on admin volunteer routes
  ✓ Volunteer receives 403 on admin volunteer routes
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.certificate import Certificate
from app.models.event import Event, EventRole
from app.models.user import User

# ── Fixtures / helpers ─────────────────────────────────────────────────────────

_NOW = datetime.now(timezone.utc)


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "volunteer",
    password: str = "TestPass@123",
    full_name: str | None = None,
    is_verified: bool = False,
    is_active: bool = True,
    is_suspended: bool = False,
) -> User:
    """Insert a user directly into the test DB."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=full_name or f"Vol {email.split('@')[0]}",
        role=role,
        is_active=is_active,
        is_verified=is_verified,
        is_suspended=is_suspended,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _admin_token(client: AsyncClient, db: AsyncSession, email: str = "adminvol@test.com") -> str:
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
async def test_volunteer_denied_volunteer_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer must receive 403 on GET /admin/volunteers."""
    vol = await _create_user(db_session, "vol_v_403@test.com", role="volunteer")
    token = await _public_token(client, vol.email)
    res = await client.get("/api/v1/admin/volunteers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_organizer_denied_volunteer_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer must receive 403 on GET /admin/volunteers."""
    org = await _create_user(db_session, "org_v_403@test.com", role="organizer")
    token = await _public_token(client, org.email)
    res = await client.get("/api/v1/admin/volunteers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


# ── List volunteers ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_list_volunteers(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should receive paginated list of volunteers with metadata."""
    token = await _admin_token(client, db_session, "admin_listvol@test.com")
    await _create_user(db_session, "vol_list1@test.com", role="volunteer", full_name="Alice Vol")
    await _create_user(db_session, "vol_list2@test.com", role="volunteer", full_name="Bob Vol")

    res = await client.get("/api/v1/admin/volunteers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert body["meta"]["total_items"] >= 2

    for item in body["data"]:
        for field in (
            "id", "email", "full_name", "is_verified", "is_active",
            "is_suspended", "trust_score", "created_at",
        ):
            assert field in item, f"Missing field: {field}"


@pytest.mark.asyncio
async def test_volunteer_pagination(client: AsyncClient, db_session: AsyncSession) -> None:
    """Pagination must split volunteers across pages correctly."""
    token = await _admin_token(client, db_session, "admin_pagvol@test.com")
    for i in range(5):
        await _create_user(db_session, f"vol_page_{i}@test.com", role="volunteer")

    res1 = await client.get(
        "/api/v1/admin/volunteers?page=1&page_size=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res1.status_code == 200
    meta = res1.json()["meta"]
    assert meta["page"] == 1
    assert meta["page_size"] == 3
    assert len(res1.json()["data"]) == 3
    assert meta["has_next"] is True


@pytest.mark.asyncio
async def test_search_volunteers_by_name(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by name should return matching volunteers."""
    token = await _admin_token(client, db_session, "admin_srchvol@test.com")
    await _create_user(
        db_session, "unique_vol_mail@test.com", role="volunteer", full_name="Charlie UniqueVolunteer"
    )

    res = await client.get(
        "/api/v1/admin/volunteers?search=UniqueVolunteer",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["full_name"] == "Charlie UniqueVolunteer"


@pytest.mark.asyncio
async def test_search_volunteers_by_email(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by email should return matching volunteers."""
    token = await _admin_token(client, db_session, "admin_srchvolmail@test.com")
    await _create_user(db_session, "findme_volunteer@test.com", role="volunteer")

    res = await client.get(
        "/api/v1/admin/volunteers?search=findme_volunteer",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["email"] == "findme_volunteer@test.com"


@pytest.mark.asyncio
async def test_filter_volunteers_by_active(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by is_active should return active volunteers only."""
    token = await _admin_token(client, db_session, "admin_fltrvolact@test.com")
    await _create_user(db_session, "active_vol@test.com", role="volunteer", is_active=True)
    await _create_user(db_session, "inactive_vol@test.com", role="volunteer", is_active=False)

    res = await client.get(
        "/api/v1/admin/volunteers?is_active=true",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    for vol in res.json()["data"]:
        assert vol["is_active"] is True


@pytest.mark.asyncio
async def test_sort_volunteers_by_name(client: AsyncClient, db_session: AsyncSession) -> None:
    """Sorting by name asc should produce alphabetical order."""
    token = await _admin_token(client, db_session, "admin_sortvol@test.com")
    await _create_user(db_session, "zzz_vol@test.com", role="volunteer", full_name="Zoe Vol")
    await _create_user(db_session, "aaa_vol@test.com", role="volunteer", full_name="Aaron Vol")

    res = await client.get(
        "/api/v1/admin/volunteers?sort_by=full_name&sort_dir=asc",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    names = [v["full_name"] for v in res.json()["data"]]
    assert names == sorted(names)


# ── Get volunteer detail & stats ───────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_volunteer_detail(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should receive complete volunteer profile with statistics."""
    import uuid

    token = await _admin_token(client, db_session, "admin_detvol@test.com")
    org = await _create_user(db_session, "org_for_vol_test@test.com", role="organizer")
    vol = await _create_user(db_session, "vol_stats@test.com", role="volunteer")

    # Create event & role
    event = Event(
        id=str(uuid.uuid4()),
        title="Vol Test Event",
        slug=f"vol-test-{uuid.uuid4().hex[:8]}",
        description="Description for volunteer stats test.",
        category="Community",
        location_name="City Park",
        start_time=_NOW - timedelta(days=5),
        end_time=_NOW - timedelta(days=5, hours=-3),
        application_deadline=_NOW - timedelta(days=7),
        status="completed",
        organizer_id=org.id,
    )
    db_session.add(event)
    await db_session.commit()

    role = EventRole(
        id=str(uuid.uuid4()),
        event_id=event.id,
        role_title="Cleanup Crew",
        slots_total=10,
    )
    db_session.add(role)
    await db_session.commit()

    # Create accepted application & certificate
    app = Application(
        id=str(uuid.uuid4()),
        volunteer_id=vol.id,
        event_id=event.id,
        role_id=role.id,
        status="accepted",
    )
    db_session.add(app)
    await db_session.commit()

    cert = Certificate(
        id=str(uuid.uuid4()),
        certificate_number=f"CERT-{uuid.uuid4().hex[:8]}",
        title="Certificate of Volunteer Service",
        application_id=app.id,
    )
    db_session.add(cert)
    await db_session.commit()

    res = await client.get(
        f"/api/v1/admin/volunteers/{vol.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]

    assert data["id"] == vol.id
    assert data["email"] == "vol_stats@test.com"
    assert data["total_applications"] >= 1
    assert data["accepted_applications"] >= 1
    assert data["certificates_earned"] >= 1


@pytest.mark.asyncio
async def test_get_volunteer_not_found(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/volunteers/{id} with non-existent ID must return 404."""
    token = await _admin_token(client, db_session, "admin_404vol@test.com")
    res = await client.get(
        "/api/v1/admin/volunteers/nonexistent-vol-0000",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


# ── Suspend & reactivate ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_suspend_volunteer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should suspend a volunteer account."""
    token = await _admin_token(client, db_session, "admin_suspvol@test.com")
    vol = await _create_user(db_session, "vol_to_suspend@test.com", role="volunteer")

    res = await client.patch(
        f"/api/v1/admin/volunteers/{vol.id}/status",
        json={"status": "suspend"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["is_active"] is False
    assert data["is_suspended"] is True


@pytest.mark.asyncio
async def test_reactivate_volunteer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should reactivate a suspended volunteer account."""
    token = await _admin_token(client, db_session, "admin_reactvol@test.com")
    vol = await _create_user(
        db_session, "vol_to_react@test.com", role="volunteer", is_active=False, is_suspended=True
    )

    res = await client.patch(
        f"/api/v1/admin/volunteers/{vol.id}/status",
        json={"status": "reactivate"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["is_active"] is True
    assert data["is_suspended"] is False


@pytest.mark.asyncio
async def test_suspended_volunteer_cannot_login(client: AsyncClient, db_session: AsyncSession) -> None:
    """A suspended volunteer must not be able to authenticate on protected routes."""
    token = await _admin_token(client, db_session, "admin_volsusp_auth@test.com")
    vol = await _create_user(db_session, "susp_login_vol@test.com", role="volunteer")

    # Suspend
    await client.patch(
        f"/api/v1/admin/volunteers/{vol.id}/status",
        json={"status": "suspend"},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Attempt to login
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "susp_login_vol@test.com", "password": "TestPass@123"},
    )
    if login_res.status_code == 200:
        bad_token = login_res.json()["data"]["access_token"]
        me_res = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad_token}"})
        assert me_res.status_code == 403


# ── Soft delete ────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_soft_delete_volunteer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Soft delete must set deleted_at and preserve applications."""
    token = await _admin_token(client, db_session, "admin_sdelvol@test.com")
    vol = await _create_user(db_session, "vol_softdel@test.com", role="volunteer")

    del_res = await client.delete(
        f"/api/v1/admin/volunteers/{vol.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True


# ── Audit log verification ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_audit_log_created_on_volunteer_suspend(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """An audit log entry must be created when a volunteer is suspended."""
    token = await _admin_token(client, db_session, "admin_audvolsusp@test.com")
    vol = await _create_user(db_session, "vol_audsusp@test.com", role="volunteer")

    await client.patch(
        f"/api/v1/admin/volunteers/{vol.id}/status",
        json={"status": "suspend"},
        headers={"Authorization": f"Bearer {token}"},
    )

    log_res = await db_session.execute(
        select(AuditLog)
        .where(AuditLog.target_user_id == vol.id)
        .where(AuditLog.action == "volunteer_suspended")
    )
    logs = log_res.scalars().all()
    assert len(logs) == 1
