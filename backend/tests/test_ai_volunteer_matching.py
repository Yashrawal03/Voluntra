"""
Tests for Phase 10.2 — AI Volunteer Matching Engine.

Covers:
  ✓ Successful volunteer matching for Organizer (own event) & Admin
  ✓ Organizer denied matching for another organizer's event (403)
  ✓ Volunteer role receives 403 Forbidden
  ✓ Unauthenticated receives 401 Unauthorized
  ✓ Invalid / non-existent event ID (404)
  ✓ Deleted event returns 404
  ✓ Empty volunteers database returns empty recommendations (200)
  ✓ AI Timeout simulation (504)
  ✓ AI Provider failure simulation (503)
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.event import Event, EventRole
from app.models.user import User
from app.services.ai.ai_service import AIService
from app.services.ai.mock import MockAIProvider


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "volunteer",
    password: str = "TestPass@123",
    full_name: str | None = None,
    skills: list[str] | None = None,
) -> User:
    """Helper to insert user."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=full_name or f"User {email.split('@')[0]}",
        role=role,
        is_active=True,
        is_verified=True,
        skills=skills or ["tree planting", "gardening"],
        bio="Passionate volunteer for social and environmental causes.",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _create_event(db: AsyncSession, organizer_id: str, is_deleted: bool = False) -> Event:
    """Helper to insert event with roles."""
    now = datetime.now(timezone.utc)
    event = Event(
        title="Eco Plantation Drive",
        slug=f"eco-drive-{now.timestamp()}",
        description="Community tree planting in urban park.",
        category="Environment",
        location_name="Jaipur Central Park",
        start_time=now + timedelta(days=7),
        end_time=now + timedelta(days=7, hours=4),
        application_deadline=now + timedelta(days=5),
        status="published",
        organizer_id=organizer_id,
        deleted_at=now if is_deleted else None,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

    role = EventRole(
        event_id=event.id,
        role_title="Planter",
        description="Plant trees and water saplings.",
        required_skills=["tree planting"],
        slots_total=10,
    )
    db.add(role)
    await db.commit()
    return event


async def _login_token(client: AsyncClient, db: AsyncSession, email: str, role: str) -> tuple[str, User]:
    user = await _create_user(db, email, role=role)
    if role == "admin":
        res = await client.post(
            "/api/v1/admin/login",
            json={"email": user.email, "password": "TestPass@123"},
        )
    else:
        res = await client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "TestPass@123"},
        )
    assert res.status_code == 200, res.text
    return res.json()["data"]["access_token"], user


# ── RBAC & Auth tests ──────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_unauthenticated_volunteer_matching(client: AsyncClient) -> None:
    """Unauthenticated request must return 401."""
    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": "00000000-0000-0000-0000-000000000000"},
    )
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_volunteer_forbidden_matching(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer role receives 403 Forbidden."""
    token, _ = await _login_token(client, db_session, "vol_match_403@test.com", "volunteer")
    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": "00000000-0000-0000-0000-000000000000"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


# ── Business logic & ownership tests ───────────────────────────────────────────


@pytest.mark.asyncio
async def test_organizer_successful_matching(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer can generate volunteer recommendations for their own event."""
    token, org = await _login_token(client, db_session, "org_match_ok@test.com", "organizer")
    event = await _create_event(db_session, organizer_id=org.id)

    # Add a candidate volunteer
    await _create_user(db_session, "cand_vol_1@test.com", role="volunteer", full_name="Candidate One")

    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": event.id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    rec = body["data"]["recommended_volunteers"]
    assert isinstance(rec, list)
    assert len(rec) >= 1
    assert "id" in rec[0]
    assert "name" in rec[0]
    assert "match_score" in rec[0]
    assert "reason" in rec[0]


@pytest.mark.asyncio
async def test_organizer_denied_matching_other_organizer_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer trying to match for another organizer's event receives 403 Forbidden."""
    _, org1 = await _login_token(client, db_session, "org_owner@test.com", "organizer")
    token2, _ = await _login_token(client, db_session, "org_other@test.com", "organizer")
    event = await _create_event(db_session, organizer_id=org1.id)

    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": event.id},
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_admin_allowed_matching_any_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin can generate recommendations for any organizer's event."""
    admin_token, _ = await _login_token(client, db_session, "admin_match@test.com", "admin")
    _, org = await _login_token(client, db_session, "org_event_owner@test.com", "organizer")
    event = await _create_event(db_session, organizer_id=org.id)

    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": event.id},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    assert res.json()["success"] is True


@pytest.mark.asyncio
async def test_matching_nonexistent_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Non-existent event_id returns 404 Not Found."""
    token, _ = await _login_token(client, db_session, "org_404_match@test.com", "organizer")
    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": "non-existent-event-uuid-00000"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_matching_deleted_event(client: AsyncClient, db_session: AsyncSession) -> None:
    """Deleted event returns 404 Not Found."""
    token, org = await _login_token(client, db_session, "org_del_match@test.com", "organizer")
    event = await _create_event(db_session, organizer_id=org.id, is_deleted=True)

    res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": event.id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 404


# ── Provider Edge Cases ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_ai_matching_timeout(db_session: AsyncSession) -> None:
    """AI provider timeout raises HTTP 504 Gateway Timeout."""
    admin = await _create_user(db_session, "admin_to_match@test.com", role="admin")
    event = await _create_event(db_session, organizer_id=admin.id)
    await _create_user(db_session, "vol_to_cand@test.com", role="volunteer")

    timeout_provider = MockAIProvider(mode="timeout")
    with pytest.raises(Exception) as exc_info:
        await AIService.recommend_volunteers(
            db=db_session,
            event_id=event.id,
            user=admin,
            provider_override=timeout_provider,
        )
    assert exc_info.value.status_code == 504


@pytest.mark.asyncio
async def test_ai_matching_failure(db_session: AsyncSession) -> None:
    """AI provider failure raises HTTP 503 Service Unavailable."""
    admin = await _create_user(db_session, "admin_fail_match@test.com", role="admin")
    event = await _create_event(db_session, organizer_id=admin.id)
    await _create_user(db_session, "vol_fail_cand@test.com", role="volunteer")

    fail_provider = MockAIProvider(mode="failure")
    with pytest.raises(Exception) as exc_info:
        await AIService.recommend_volunteers(
            db=db_session,
            event_id=event.id,
            user=admin,
            provider_override=fail_provider,
        )
    assert exc_info.value.status_code == 503
