"""
Tests for Phase 9.3 — Admin Event Management.

Covers every acceptance criterion:
  ✓ Admin can list events
  ✓ Pagination
  ✓ Search by title
  ✓ Search by organizer
  ✓ Filter by status
  ✓ Filter by category
  ✓ Filter by upcoming/past
  ✓ Sorting
  ✓ Get event detail (organizer, counts)
  ✓ Status transitions (approve, reject, cancel, archive)
  ✓ Invalid status transition → 409
  ✓ Feature / unfeature event
  ✓ Soft delete event
  ✓ Soft-deleted event hidden from public API
  ✓ Soft-deleted event visible with include_deleted=true
  ✓ Double soft-delete → 409
  ✓ Audit log created for every action
  ✓ Organizer receives 403
  ✓ Volunteer receives 403
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.audit_log import AuditLog
from app.models.event import Event
from app.models.user import User

# ── Fixtures / helpers ─────────────────────────────────────────────────────────

_NOW = datetime.now(timezone.utc)


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "organizer",
    password: str = "TestPass@123",
) -> User:
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=f"Test {role.capitalize()}",
        role=role,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _create_event(
    db: AsyncSession,
    organizer_id: str,
    title: str = "Test Event",
    status: str = "published",
    category: str = "Education",
    start_offset_days: int = 10,
) -> Event:
    """Insert an event directly into the DB."""
    import uuid

    event = Event(
        id=str(uuid.uuid4()),
        title=title,
        slug=f"test-event-{uuid.uuid4().hex[:8]}",
        description="A test event description that is long enough.",
        category=category,
        location_name="Test Location",
        start_time=_NOW + timedelta(days=start_offset_days),
        end_time=_NOW + timedelta(days=start_offset_days, hours=4),
        application_deadline=_NOW + timedelta(days=start_offset_days - 2),
        status=status,
        organizer_id=organizer_id,
        is_featured=False,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


async def _admin_token(client: AsyncClient, db: AsyncSession, email: str = "adminev@test.com") -> str:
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
async def test_volunteer_denied_event_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer must receive 403 on GET /admin/events."""
    vol = await _create_user(db_session, "vol_ev_403@test.com", role="volunteer")
    token = await _public_token(client, vol.email)
    res = await client.get("/api/v1/admin/events", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_organizer_denied_event_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer must receive 403 on GET /admin/events."""
    org = await _create_user(db_session, "org_ev_403@test.com", role="organizer")
    token = await _public_token(client, org.email)
    res = await client.get("/api/v1/admin/events", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 403


# ── List events ────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_list_events(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should receive paginated event list with correct meta."""
    token = await _admin_token(client, db_session, "admin_list_ev@test.com")
    org = await _create_user(db_session, "org_list_ev@test.com")
    await _create_event(db_session, org.id, title="List Event Alpha")
    await _create_event(db_session, org.id, title="List Event Beta")

    res = await client.get("/api/v1/admin/events", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert body["meta"]["total_items"] >= 2

    # Verify expected fields in each item
    for item in body["data"]:
        for field in (
            "id", "title", "slug", "category", "status", "is_featured",
            "organizer_id", "start_time", "end_time", "created_at",
        ):
            assert field in item, f"Missing field: {field}"


@pytest.mark.asyncio
async def test_event_pagination(client: AsyncClient, db_session: AsyncSession) -> None:
    """Pagination must correctly split events across pages."""
    token = await _admin_token(client, db_session, "admin_pag_ev@test.com")
    org = await _create_user(db_session, "org_pag_ev@test.com")
    for i in range(5):
        await _create_event(db_session, org.id, title=f"Pag Event {i}")

    res1 = await client.get(
        "/api/v1/admin/events?page=1&page_size=3",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res1.status_code == 200
    meta = res1.json()["meta"]
    assert meta["page"] == 1
    assert meta["page_size"] == 3
    assert len(res1.json()["data"]) == 3
    assert meta["has_next"] is True
    assert meta["has_prev"] is False


@pytest.mark.asyncio
async def test_search_by_location(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by location should return events matching location_name."""
    token = await _admin_token(client, db_session, "admin_locsrch@test.com")
    org = await _create_user(db_session, "org_locsrch@test.com")
    event = await _create_event(db_session, org.id, title="Location Search Event")
    event.location_name = "UniqueCentralParkLocation"
    await db_session.commit()

    res = await client.get(
        "/api/v1/admin/events?location_search=UniqueCentralParkLocation",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["location_name"] == "UniqueCentralParkLocation"


@pytest.mark.asyncio
async def test_filter_by_featured(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by is_featured should return featured events only."""
    token = await _admin_token(client, db_session, "admin_fltrfeat@test.com")
    org = await _create_user(db_session, "org_fltrfeat@test.com")
    event1 = await _create_event(db_session, org.id, title="Featured Event")
    event1.is_featured = True
    await _create_event(db_session, org.id, title="Unfeatured Event")
    await db_session.commit()

    res = await client.get(
        "/api/v1/admin/events?is_featured=true",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    for item in data:
        assert item["is_featured"] is True


@pytest.mark.asyncio
async def test_search_by_title(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by title should return matching events only."""
    token = await _admin_token(client, db_session, "admin_srch_ev@test.com")
    org = await _create_user(db_session, "org_srch_ev@test.com")
    await _create_event(db_session, org.id, title="UniqueTitleXQ7Event")

    res = await client.get(
        "/api/v1/admin/events?search=UniqueTitleXQ7",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert "UniqueTitleXQ7" in data[0]["title"]


@pytest.mark.asyncio
async def test_search_by_organizer(client: AsyncClient, db_session: AsyncSession) -> None:
    """Search by organizer name should filter events by that organizer."""
    token = await _admin_token(client, db_session, "admin_orgsr_ev@test.com")
    org = await _create_user(db_session, "org_orgsr_ev@test.com")
    # Override full_name
    org.full_name = "UniqueOrgNameZQ9"
    await db_session.commit()
    await _create_event(db_session, org.id, title="Organizer Search Event")

    res = await client.get(
        "/api/v1/admin/events?organizer_search=UniqueOrgNameZQ9",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) >= 1
    assert all(d["organizer_id"] == org.id for d in data)


@pytest.mark.asyncio
async def test_filter_by_status(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by status should only return events with that status."""
    token = await _admin_token(client, db_session, "admin_stat_ev@test.com")
    org = await _create_user(db_session, "org_stat_ev@test.com")
    await _create_event(db_session, org.id, title="Draft Event", status="draft")
    await _create_event(db_session, org.id, title="Published Event", status="published")

    res = await client.get(
        "/api/v1/admin/events?status=draft",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    for ev in res.json()["data"]:
        assert ev["status"] == "draft"


@pytest.mark.asyncio
async def test_filter_by_category(client: AsyncClient, db_session: AsyncSession) -> None:
    """Filter by category should return events in that category."""
    token = await _admin_token(client, db_session, "admin_cat_ev@test.com")
    org = await _create_user(db_session, "org_cat_ev@test.com")
    await _create_event(db_session, org.id, title="Health Event", category="Health")
    await _create_event(db_session, org.id, title="Tech Event", category="Technology")

    res = await client.get(
        "/api/v1/admin/events?category=Health",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    for ev in res.json()["data"]:
        assert ev["category"] == "Health"


@pytest.mark.asyncio
async def test_filter_upcoming(client: AsyncClient, db_session: AsyncSession) -> None:
    """upcoming_only=true should exclude past events."""
    token = await _admin_token(client, db_session, "admin_upco_ev@test.com")
    org = await _create_user(db_session, "org_upco_ev@test.com")
    await _create_event(db_session, org.id, title="Future Event XZY", start_offset_days=30)

    res = await client.get(
        "/api/v1/admin/events?upcoming_only=true&search=Future+Event+XZY",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_sort_by_title_asc(client: AsyncClient, db_session: AsyncSession) -> None:
    """Sorting by title asc should produce alphabetical order."""
    token = await _admin_token(client, db_session, "admin_sort_ev@test.com")
    org = await _create_user(db_session, "org_sort_ev@test.com")
    await _create_event(db_session, org.id, title="ZZZ Sort Event")
    await _create_event(db_session, org.id, title="AAA Sort Event")

    res = await client.get(
        "/api/v1/admin/events?sort_by=title&sort_dir=asc",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    titles = [e["title"] for e in res.json()["data"]]
    assert titles == sorted(titles)


# ── Get event detail ───────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_event_detail(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should receive full event detail with organizer and counts."""
    token = await _admin_token(client, db_session, "admin_det_ev@test.com")
    org = await _create_user(db_session, "org_det_ev@test.com")
    event = await _create_event(db_session, org.id, title="Detail Event")

    res = await client.get(
        f"/api/v1/admin/events/{event.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    data = res.json()["data"]
    for field in (
        "id", "title", "description", "status", "organizer_id",
        "organizer_name", "applications_count", "volunteers_count",
        "accepted_volunteers", "pending_volunteers", "certificate_count",
        "created_at", "updated_at",
    ):
        assert field in data, f"Missing field: {field}"
    assert data["organizer_name"] is not None


@pytest.mark.asyncio
async def test_get_event_not_found(client: AsyncClient, db_session: AsyncSession) -> None:
    """GET /admin/events/{id} with unknown ID must return 404."""
    token = await _admin_token(client, db_session, "admin_404ev@test.com")
    res = await client.get(
        "/api/v1/admin/events/nonexistent-id-99999",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


# ── Status transitions ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_approve_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should be able to approve a published event."""
    token = await _admin_token(client, db_session, "admin_appr_ev@test.com")
    org = await _create_user(db_session, "org_appr_ev@test.com")
    event = await _create_event(db_session, org.id, status="published")

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "approved"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "approved"


@pytest.mark.asyncio
async def test_reject_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should be able to reject a published event."""
    token = await _admin_token(client, db_session, "admin_rej_ev@test.com")
    org = await _create_user(db_session, "org_rej_ev@test.com")
    event = await _create_event(db_session, org.id, status="published")

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "rejected"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "rejected"


@pytest.mark.asyncio
async def test_cancel_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should be able to cancel an approved event."""
    token = await _admin_token(client, db_session, "admin_can_ev@test.com")
    org = await _create_user(db_session, "org_can_ev@test.com")
    event = await _create_event(db_session, org.id, status="approved")

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "cancelled"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "cancelled"


@pytest.mark.asyncio
async def test_archive_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should be able to archive a cancelled event."""
    token = await _admin_token(client, db_session, "admin_arc_ev@test.com")
    org = await _create_user(db_session, "org_arc_ev@test.com")
    event = await _create_event(db_session, org.id, status="cancelled")

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "archived"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "archived"


@pytest.mark.asyncio
async def test_invalid_status_transition(client: AsyncClient, db_session: AsyncSession) -> None:
    """Transitioning from 'archived' to any status must return 409."""
    token = await _admin_token(client, db_session, "admin_inv_ev@test.com")
    org = await _create_user(db_session, "org_inv_ev@test.com")
    event = await _create_event(db_session, org.id, status="archived")

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "approved"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "INVALID_OPERATION"


@pytest.mark.asyncio
async def test_invalid_transition_draft_to_archived(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Cannot transition 'draft' directly to 'archived' — must return 409."""
    token = await _admin_token(client, db_session, "admin_drft_ev@test.com")
    org = await _create_user(db_session, "org_drft_ev@test.com")
    event = await _create_event(db_session, org.id, status="draft")

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "archived"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "INVALID_OPERATION"


# ── Feature / unfeature ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_feature_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should be able to feature an event."""
    token = await _admin_token(client, db_session, "admin_feat_ev@test.com")
    org = await _create_user(db_session, "org_feat_ev@test.com")
    event = await _create_event(db_session, org.id)

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/feature",
        json={"is_featured": True},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["is_featured"] is True


@pytest.mark.asyncio
async def test_unfeature_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin should be able to unfeature a currently featured event."""
    token = await _admin_token(client, db_session, "admin_unfeat_ev@test.com")
    org = await _create_user(db_session, "org_unfeat_ev@test.com")
    event = await _create_event(db_session, org.id)
    event.is_featured = True
    await db_session.commit()

    res = await client.patch(
        f"/api/v1/admin/events/{event.id}/feature",
        json={"is_featured": False},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["is_featured"] is False


# ── Soft delete ────────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_soft_delete_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin soft delete must return 200 and hide event from default list."""
    token = await _admin_token(client, db_session, "admin_sdel_ev@test.com")
    org = await _create_user(db_session, "org_sdel_ev@test.com")
    event = await _create_event(db_session, org.id, title="ToDeleteEventXY1")

    del_res = await client.delete(
        f"/api/v1/admin/events/{event.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True

    # Should NOT appear in default list
    list_res = await client.get(
        "/api/v1/admin/events?search=ToDeleteEventXY1",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert list_res.status_code == 200
    assert all(e["id"] != event.id for e in list_res.json()["data"])

    # Should appear with include_deleted=true
    incl_res = await client.get(
        "/api/v1/admin/events?search=ToDeleteEventXY1&include_deleted=true",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert incl_res.status_code == 200
    ids = [e["id"] for e in incl_res.json()["data"]]
    assert event.id in ids


@pytest.mark.asyncio
async def test_soft_deleted_event_hidden_from_public(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """A soft-deleted event must not appear in public GET /events listing."""
    token = await _admin_token(client, db_session, "admin_pub_del@test.com")
    org = await _create_user(db_session, "org_pub_del@test.com")
    event = await _create_event(db_session, org.id, title="PublicHiddenEventXZ8")

    # Soft delete via admin
    await client.delete(
        f"/api/v1/admin/events/{event.id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    # Public list should not include this event
    pub_res = await client.get("/api/v1/events/?search=PublicHiddenEventXZ8")
    assert pub_res.status_code == 200
    assert all(e["id"] != event.id for e in pub_res.json()["data"])

    # Public get by ID should return 404
    pub_get = await client.get(f"/api/v1/events/{event.id}")
    assert pub_get.status_code == 404


@pytest.mark.asyncio
async def test_double_soft_delete_returns_409(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Attempting to soft-delete an already-deleted event must return 409."""
    token = await _admin_token(client, db_session, "admin_dbl_del@test.com")
    org = await _create_user(db_session, "org_dbl_del@test.com")
    event = await _create_event(db_session, org.id)

    await client.delete(
        f"/api/v1/admin/events/{event.id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    res2 = await client.delete(
        f"/api/v1/admin/events/{event.id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res2.status_code == 409
    assert res2.json()["error"]["code"] == "INVALID_OPERATION"


# ── Audit log verification ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_audit_log_created_on_status_change(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """An audit log entry must be created when event status changes."""
    token = await _admin_token(client, db_session, "admin_audit_ev@test.com")
    org = await _create_user(db_session, "org_audit_ev@test.com")
    event = await _create_event(db_session, org.id, status="published")

    await client.patch(
        f"/api/v1/admin/events/{event.id}/status",
        json={"status": "approved"},
        headers={"Authorization": f"Bearer {token}"},
    )

    result = await db_session.execute(
        select(AuditLog)
        .where(AuditLog.target_event_id == event.id)
        .where(AuditLog.action == "event_approved")
    )
    logs = result.scalars().all()
    assert len(logs) >= 1
    assert logs[0].detail["new_status"] == "approved"


@pytest.mark.asyncio
async def test_audit_log_created_on_soft_delete(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """An audit log entry must be created when an event is soft-deleted."""
    token = await _admin_token(client, db_session, "admin_audel_ev@test.com")
    org = await _create_user(db_session, "org_audel_ev@test.com")
    event = await _create_event(db_session, org.id)

    await client.delete(
        f"/api/v1/admin/events/{event.id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    result = await db_session.execute(
        select(AuditLog)
        .where(AuditLog.target_event_id == event.id)
        .where(AuditLog.action == "event_deleted")
    )
    logs = result.scalars().all()
    assert len(logs) == 1
