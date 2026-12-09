"""
Tests for Phase 10.3 — AI Event Recommendation System.

Covers:
  ✓ Successful personalized event recommendations for Volunteer (200)
  ✓ Exclusion of events already applied to by the volunteer
  ✓ Exclusion of expired, deleted, or draft events
  ✓ Organizer role receives 403 Forbidden
  ✓ Admin role receives 403 Forbidden
  ✓ Unauthenticated receives 401 Unauthorized
  ✓ Empty candidate events database returns empty recommendations (200)
  ✓ AI Timeout simulation (504)
  ✓ AI Provider failure simulation (503)
  ✓ Graceful fallback when AI returns non-JSON text
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.application import Application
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
        skills=skills or ["teaching", "mentoring"],
        bio="Passionate volunteer for education and youth empowerment.",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _create_event(
    db: AsyncSession,
    organizer_id: str,
    title: str = "Teaching Workshop",
    category: str = "Education",
    status: str = "published",
    is_deleted: bool = False,
    days_in_future: int = 7,
) -> Event:
    """Helper to insert event with roles."""
    now = datetime.now(timezone.utc)
    event = Event(
        title=title,
        slug=f"{title.lower().replace(' ', '-')}-{now.timestamp()}",
        description="Help teach underprivileged children.",
        category=category,
        location_name="Delhi Public Library",
        start_time=now + timedelta(days=days_in_future),
        end_time=now + timedelta(days=days_in_future, hours=3),
        application_deadline=now + timedelta(days=days_in_future - 1),
        status=status,
        organizer_id=organizer_id,
        deleted_at=now if is_deleted else None,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

    role = EventRole(
        event_id=event.id,
        role_title="Tutor",
        description="Teach math and science.",
        required_skills=["teaching"],
        slots_total=5,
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
async def test_unauthenticated_event_recommendation(client: AsyncClient) -> None:
    """Unauthenticated request must return 401 Unauthorized."""
    res = await client.get("/api/v1/ai/event-recommendations")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_organizer_forbidden_event_recommendation(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer role receives 403 Forbidden."""
    token, _ = await _login_token(client, db_session, "org_rec_403@test.com", "organizer")
    res = await client.get(
        "/api/v1/ai/event-recommendations",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_admin_forbidden_event_recommendation(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin role receives 403 Forbidden."""
    token, _ = await _login_token(client, db_session, "admin_rec_403@test.com", "admin")
    res = await client.get(
        "/api/v1/ai/event-recommendations",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


# ── Business logic tests ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_volunteer_successful_event_recommendations(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer gets personalized upcoming event recommendations."""
    vol_token, vol = await _login_token(client, db_session, "vol_rec_ok@test.com", "volunteer")
    org = await _create_user(db_session, "org_event_pub@test.com", role="organizer")
    event = await _create_event(db_session, organizer_id=org.id, title="Science Fair Mentor")

    res = await client.get(
        "/api/v1/ai/event-recommendations",
        headers={"Authorization": f"Bearer {vol_token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    rec = body["data"]["recommended_events"]
    assert isinstance(rec, list)
    assert len(rec) >= 1
    assert rec[0]["event_id"] == event.id
    assert "title" in rec[0]
    assert "match_score" in rec[0]
    assert "reason" in rec[0]


@pytest.mark.asyncio
async def test_already_applied_events_excluded(client: AsyncClient, db_session: AsyncSession) -> None:
    """Events already applied to by the volunteer are excluded from recommendations."""
    vol_token, vol = await _login_token(client, db_session, "vol_applied@test.com", "volunteer")
    org = await _create_user(db_session, "org_applied@test.com", role="organizer")
    event_applied = await _create_event(db_session, organizer_id=org.id, title="Applied Event")
    event_fresh = await _create_event(db_session, organizer_id=org.id, title="Fresh Event")

    # Insert application for event_applied
    application = Application(
        event_id=event_applied.id,
        volunteer_id=vol.id,
        status="pending",
    )
    db_session.add(application)
    await db_session.commit()

    res = await client.get(
        "/api/v1/ai/event-recommendations",
        headers={"Authorization": f"Bearer {vol_token}"},
    )
    assert res.status_code == 200
    rec = res.json()["data"]["recommended_events"]
    rec_event_ids = [r["event_id"] for r in rec]

    assert event_applied.id not in rec_event_ids
    assert event_fresh.id in rec_event_ids


@pytest.mark.asyncio
async def test_expired_or_deleted_events_excluded(client: AsyncClient, db_session: AsyncSession) -> None:
    """Expired or deleted events are excluded from recommendations."""
    vol_token, _ = await _login_token(client, db_session, "vol_exp_del@test.com", "volunteer")
    org = await _create_user(db_session, "org_exp_del@test.com", role="organizer")

    await _create_event(db_session, organizer_id=org.id, title="Deleted Event", is_deleted=True)
    await _create_event(db_session, organizer_id=org.id, title="Expired Event", days_in_future=-2)
    await _create_event(db_session, organizer_id=org.id, title="Draft Event", status="draft")

    res = await client.get(
        "/api/v1/ai/event-recommendations",
        headers={"Authorization": f"Bearer {vol_token}"},
    )
    assert res.status_code == 200
    rec = res.json()["data"]["recommended_events"]
    assert len(rec) == 0


@pytest.mark.asyncio
async def test_no_candidate_events_returns_empty_list(client: AsyncClient, db_session: AsyncSession) -> None:
    """When no eligible candidate events exist in DB, returns 200 with empty list."""
    vol_token, _ = await _login_token(client, db_session, "vol_no_events@test.com", "volunteer")

    res = await client.get(
        "/api/v1/ai/event-recommendations",
        headers={"Authorization": f"Bearer {vol_token}"},
    )
    assert res.status_code == 200
    assert res.json()["data"]["recommended_events"] == []


# ── Provider Edge Cases ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_ai_recommendation_timeout(db_session: AsyncSession) -> None:
    """AI provider timeout raises HTTP 504 Gateway Timeout."""
    vol = await _create_user(db_session, "vol_to_rec@test.com", role="volunteer")
    org = await _create_user(db_session, "org_to_rec@test.com", role="organizer")
    await _create_event(db_session, organizer_id=org.id)

    timeout_provider = MockAIProvider(mode="timeout")
    with pytest.raises(Exception) as exc_info:
        await AIService.recommend_events(
            db=db_session,
            user=vol,
            provider_override=timeout_provider,
        )
    assert exc_info.value.status_code == 504


@pytest.mark.asyncio
async def test_ai_recommendation_failure(db_session: AsyncSession) -> None:
    """AI provider failure raises HTTP 503 Service Unavailable."""
    vol = await _create_user(db_session, "vol_fail_rec@test.com", role="volunteer")
    org = await _create_user(db_session, "org_fail_rec@test.com", role="organizer")
    await _create_event(db_session, organizer_id=org.id)

    fail_provider = MockAIProvider(mode="failure")
    with pytest.raises(Exception) as exc_info:
        await AIService.recommend_events(
            db=db_session,
            user=vol,
            provider_override=fail_provider,
        )
    assert exc_info.value.status_code == 503


@pytest.mark.asyncio
async def test_ai_recommendation_fallback_on_invalid_json(db_session: AsyncSession) -> None:
    """Non-JSON AI output uses deterministic fallback without error."""
    vol = await _create_user(db_session, "vol_fallback@test.com", role="volunteer")
    org = await _create_user(db_session, "org_fallback@test.com", role="organizer")
    event = await _create_event(db_session, organizer_id=org.id)

    # Standard MockAIProvider returns plain text instead of JSON
    plain_text_provider = MockAIProvider(mode="success")
    res = await AIService.recommend_events(
        db=db_session,
        user=vol,
        provider_override=plain_text_provider,
    )
    assert "recommended_events" in res
    assert len(res["recommended_events"]) == 1
    assert res["recommended_events"][0]["event_id"] == event.id
    assert res["recommended_events"][0]["match_score"] == 95
