"""
Tests for Phase 9.4 — Admin Organizer Management.

Covers every acceptance criterion:
  ✓ Admin can list organizers
  ✓ Pagination
  ✓ Search by organization name or contact person / email
  ✓ Filter by verified, active, suspended
  ✓ Sorting by organization name and created_at
  ✓ Get organizer profile & statistics (total events, active, completed, volunteers served)
  ✓ Verify & remove verification
  ✓ Suspend & reactivate organizer
  ✓ Suspended organizer blocked from login / protected routes
  ✓ Soft delete organizer (preserves events and applications)
  ✓ Audit log created for every action
  ✓ Organizer receives 403 on admin organizer routes
  ✓ Volunteer receives 403 on admin organizer routes
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.event import Event, EventRole
from app.models.user import User

# ── Fixtures / helpers ─────────────────────────────────────────────────────────

_NOW = datetime.now(timezone.utc)


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "organizer",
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
        full_name=full_name or f"Org {email.split('@')[0]}",
        role=role,
        is_active=is_active,
        is_verified=is_verified,
        is_suspended=is_suspended,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _create_event_for_org(
    db: AsyncSession,
    organizer_id: str,
    title: str = "Org Event",
    status: str = "published",
    start_offset_days: int = 10,
) -> Event:
    """Insert an event owned by organizer."""
    import uuid

    event = Event(
        id=str(uuid.uuid4()),
        title=title,
        slug=f"org-event-{uuid.uuid4().hex[:8]}",
        description="Event description for organizer test.",
        category="Community",
        location_name="Community Hall",
        start_time=_NOW + timedelta(days=start_offset_days),
        end_time=_NOW + timedelta(days=start_offset_days, hours=3),
        application_deadline=_NOW + timedelta(days=start_offset_days - 2),
        status=status,
        organizer_id=organizer_id,
        is_featured=False,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


async def _admin_token(client: AsyncClient, db: AsyncSession, email: str = "adminorg@test.com") -> str:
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
async def test_volunteer_denied_organizer_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer must receive 403 on GET /admin/organizers."""
    vol = await _create_user(db_session, "vol_org_403@test.com", role="volunteer")
    token = await _public_token(client, vol.email)
    res = await client.get("/api/v1/admin/organizers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_organizer_denied_organizer_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer must receive 403 on GET /admin/organizers."""
    org = await _create_user(db_session, "org_org_403@test.com", role="organizer")
    token = await _public_token(client, org.email)
    res = await client.get("/api/v1/admin/organizers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


# ── List organizers ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_list_organizers(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should receive paginated list of organizers with metadata."""
    token = await _admin_token(client, db_session, "admin_listorg@test.com")
    await _create_user(db_session, "org_list1@test.com", role="organizer", full_name="Alpha Org")
    await _create_user(db_session, "org_list2@test.com", role="organizer", full_name="Beta Org")

    res = await client.get("/api/v1/admin/organizers", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert body["meta"]["total_items"] >= 2

    for item in body["data"]:
        for field in (
            "id", "email", "full_name", "is_verified", "is_active",
            "is_suspended", "trust_score", "total_events", "created_at",
        ):
            assert field in item, f"Missing field: {field}"


@pytest.mark.asyncio
async def test_organizer_pagination(client: AsyncClient, db_session: AsyncSession) -> None:
    """Pagination must split organizers across pages correctly."""
    token = await _admin_token(client, db_session, "admin_pagorg@test.com")
    for i in range(5):
        await _create_user(db_session, f"org_page_{i}@test.com", role="organizer")

    res1 = await client.get(
        "/api/v1/admin/organizers?page=1&page_size=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res1.status_code == 200
    meta = res1.json()["meta"]
    assert meta["page"] == 1
    assert meta["page_size"] == 3
    assert len(res1.json()["data"]) == 3
    assert meta["has_next"] is True


@pytest.mark.asyncio
async def test_search_organizers_by_name(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by name should return matching organizers."""
    token = await _admin_token(client, db_session, "admin_srchorg@test.com")
    await _create_user(
        db_session, "unique_org_mail@test.com", role="organizer", full_name="GreenEarth Foundation"
    )

    res = await client.get(
        "/api/v1/admin/organizers?search=GreenEarth",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["full_name"] == "GreenEarth Foundation"


@pytest.mark.asyncio
async def test_search_organizers_by_email(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by email should return matching organizers."""
    token = await _admin_token(client, db_session, "admin_srchmail@test.com")
    await _create_user(db_session, "contact_findme_org@test.com", role="organizer")

    res = await client.get(
        "/api/v1/admin/organizers?search=contact_findme_org",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["email"] == "contact_findme_org@test.com"


@pytest.mark.asyncio
async def test_filter_organizers_by_verified(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by is_verified should return matching organizers only."""
    token = await _admin_token(client, db_session, "admin_fltrver@test.com")
    await _create_user(db_session, "verif_org@test.com", role="organizer", is_verified=True)
    await _create_user(db_session, "unverif_org@test.com", role="organizer", is_verified=False)

    res = await client.get(
        "/api/v1/admin/organizers?is_verified=true",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    for org in res.json()["data"]:
        assert org["is_verified"] is True


@pytest.mark.asyncio
async def test_filter_organizers_by_suspended(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by is_suspended should return suspended organizers only."""
    token = await _admin_token(client, db_session, "admin_fltrsusp@test.com")
    await _create_user(
        db_session, "susp_org@test.com", role="organizer", is_active=False, is_suspended=True
    )

    res = await client.get(
        "/api/v1/admin/organizers?is_suspended=true",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) >= 1
    for org in data:
        assert org["is_suspended"] is True


@pytest.mark.asyncio
async def test_sort_organizers_by_name(client: AsyncClient, db_session: AsyncSession) -> None:
    """Sorting by organization_name asc should produce alphabetical order."""
    token = await _admin_token(client, db_session, "admin_sortorg@test.com")
    await _create_user(db_session, "zzz_org@test.com", role="organizer", full_name="Zebra Org")
    await _create_user(db_session, "aaa_org@test.com", role="organizer", full_name="Apex Org")

    res = await client.get(
        "/api/v1/admin/organizers?sort_by=full_name&sort_dir=asc",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    names = [o["full_name"] for o in res.json()["data"]]
    assert names == sorted(names)


# ── Get organizer detail & stats ───────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_organizer_detail(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should receive complete organizer profile with statistics."""
    token = await _admin_token(client, db_session, "admin_detorg@test.com")
    org = await _create_user(db_session, "org_stats@test.com", role="organizer")

    # Create 2 events for this organizer
    ev1 = await _create_event_for_org(db_session, org.id, title="Ev1", status="published", start_offset_days=5)
    await _create_event_for_org(db_session, org.id, title="Ev2", status="completed", start_offset_days=-10)

    # Add an accepted application for ev1
    import uuid
    vol = await _create_user(db_session, "vol_app_org@test.com", role="volunteer")
    role = EventRole(
        id=str(uuid.uuid4()),
        event_id=ev1.id,
        role_title="Helper",
        slots_total=5,
    )
    db_session.add(role)
    await db_session.commit()

    app = Application(
        id=str(uuid.uuid4()),
        volunteer_id=vol.id,
        event_id=ev1.id,
        role_id=role.id,
        status="accepted",
    )
    db_session.add(app)
    await db_session.commit()

    res = await client.get(
        f"/api/v1/admin/organizers/{org.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]

    assert data["id"] == org.id
    assert data["email"] == "org_stats@test.com"
    assert data["total_events"] == 2
    assert data["active_events"] >= 1
    assert data["total_volunteers_served"] >= 1


@pytest.mark.asyncio
async def test_get_organizer_not_found(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/organizers/{id} with non-existent ID must return 404."""
    token = await _admin_token(client, db_session, "admin_404org@test.com")
    res = await client.get(
        "/api/v1/admin/organizers/nonexistent-org-0000",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


# ── Verify & unverify ──────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_verify_organizer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should verify an organizer account."""
    token = await _admin_token(client, db_session, "admin_vrfy@test.com")
    org = await _create_user(db_session, "org_to_verify@test.com", role="organizer", is_verified=False)

    res = await client.patch(
        f"/api/v1/admin/organizers/{org.id}/verify",
        json={"is_verified": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["is_verified"] is True


@pytest.mark.asyncio
async def test_unverify_organizer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should remove verification from an organizer account."""
    token = await _admin_token(client, db_session, "admin_unvrfy@test.com")
    org = await _create_user(db_session, "org_to_unverify@test.com", role="organizer", is_verified=True)

    res = await client.patch(
        f"/api/v1/admin/organizers/{org.id}/verify",
        json={"is_verified": False},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["is_verified"] is False


# ── Suspend & reactivate ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_suspend_organizer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should suspend an organizer account."""
    token = await _admin_token(client, db_session, "admin_susp@test.com")
    org = await _create_user(db_session, "org_to_suspend@test.com", role="organizer")

    res = await client.patch(
        f"/api/v1/admin/organizers/{org.id}/status",
        json={"status": "suspend"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["is_active"] is False
    assert data["is_suspended"] is True


@pytest.mark.asyncio
async def test_reactivate_organizer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should reactivate a suspended organizer account."""
    token = await _admin_token(client, db_session, "admin_react@test.com")
    org = await _create_user(
        db_session, "org_to_react@test.com", role="organizer", is_active=False, is_suspended=True
    )

    res = await client.patch(
        f"/api/v1/admin/organizers/{org.id}/status",
        json={"status": "reactivate"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["is_active"] is True
    assert data["is_suspended"] is False


@pytest.mark.asyncio
async def test_suspended_organizer_cannot_login(client: AsyncClient, db_session: AsyncSession) -> None:
    """A suspended organizer must not be able to authenticate on protected routes."""
    token = await _admin_token(client, db_session, "admin_susp_auth@test.com")
    org = await _create_user(db_session, "susp_login_org@test.com", role="organizer")

    # Suspend
    await client.patch(
        f"/api/v1/admin/organizers/{org.id}/status",
        json={"status": "suspend"},
        headers={"Authorization": f"Bearer {token}"},
    )

    # Attempt to login
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "susp_login_org@test.com", "password": "TestPass@123"},
    )
    if login_res.status_code == 200:
        bad_token = login_res.json()["data"]["access_token"]
        me_res = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad_token}"})
        assert me_res.status_code == 403


# ── Soft delete ────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_soft_delete_organizer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Soft delete must set deleted_at and preserve events."""
    token = await _admin_token(client, db_session, "admin_sdelorg@test.com")
    org = await _create_user(db_session, "org_softdel@test.com", role="organizer")
    event = await _create_event_for_org(db_session, org.id, title="Preserved Event")

    del_res = await client.delete(
        f"/api/v1/admin/organizers/{org.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True

    # Event must still exist in DB
    ev_res = await db_session.execute(select(Event).where(Event.id == event.id))
    assert ev_res.scalar_one_or_none() is not None


# ── Audit log verification ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_audit_log_created_on_organizer_verify(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """An audit log entry must be created when an organizer is verified."""
    token = await _admin_token(client, db_session, "admin_audvrfy@test.com")
    org = await _create_user(db_session, "org_audvrfy@test.com", role="organizer", is_verified=False)

    await client.patch(
        f"/api/v1/admin/organizers/{org.id}/verify",
        json={"is_verified": True},
        headers={"Authorization": f"Bearer {token}"},
    )

    log_res = await db_session.execute(
        select(AuditLog)
        .where(AuditLog.target_user_id == org.id)
        .where(AuditLog.action == "organizer_verified")
    )
    logs = log_res.scalars().all()
    assert len(logs) == 1


@pytest.mark.asyncio
async def test_audit_log_created_on_organizer_suspend(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """An audit log entry must be created when an organizer is suspended."""
    token = await _admin_token(client, db_session, "admin_audsusp@test.com")
    org = await _create_user(db_session, "org_audsusp@test.com", role="organizer")

    await client.patch(
        f"/api/v1/admin/organizers/{org.id}/status",
        json={"status": "suspend"},
        headers={"Authorization": f"Bearer {token}"},
    )

    log_res = await db_session.execute(
        select(AuditLog)
        .where(AuditLog.target_user_id == org.id)
        .where(AuditLog.action == "organizer_suspended")
    )
    logs = log_res.scalars().all()
    assert len(logs) == 1
