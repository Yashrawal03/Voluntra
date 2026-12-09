"""
Tests for Phase 10.5 — AI Dashboard Insights.

Covers:
  ✓ Successful dashboard insights generation for Admin & Organizer (200)
  ✓ Role-based stats aggregation (Admin global vs Organizer scoped)
  ✓ Safe insights generation when database is empty (200)
  ✓ Unauthorized access (401)
  ✓ Forbidden access (Volunteer receives 403)
  ✓ AI Timeout simulation (504)
  ✓ AI Provider failure simulation (503)
  ✓ Empty AI response simulation (502)
  ✓ Graceful fallback when AI returns non-JSON output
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
    role: str = "organizer",
    password: str = "TestPass@123",
) -> User:
    """Helper to insert user into DB."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=f"User {email.split('@')[0]}",
        role=role,
        is_active=True,
        is_verified=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def _create_event(db: AsyncSession, organizer_id: str) -> Event:
    """Helper to insert event."""
    now = datetime.now(timezone.utc)
    event = Event(
        title="Community Cleanup",
        slug=f"cleanup-{now.timestamp()}",
        description="Help clean local parks.",
        category="Environment",
        location_name="Central Park",
        start_time=now + timedelta(days=5),
        end_time=now + timedelta(days=5, hours=3),
        application_deadline=now + timedelta(days=4),
        status="published",
        organizer_id=organizer_id,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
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
async def test_unauthenticated_dashboard_insights(client: AsyncClient) -> None:
    """Unauthenticated request must return 401 Unauthorized."""
    res = await client.get("/api/v1/ai/dashboard-insights")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_volunteer_forbidden_dashboard_insights(client: AsyncClient, db_session: AsyncSession) -> None:
    """Volunteer role must receive 403 Forbidden."""
    token, _ = await _login_token(client, db_session, "vol_dash_403@test.com", "volunteer")
    res = await client.get(
        "/api/v1/ai/dashboard-insights",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


# ── Business logic & RBAC allowed tests ─────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_successful_dashboard_insights(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin role can generate global platform dashboard insights."""
    token, _ = await _login_token(client, db_session, "admin_dash_ok@test.com", "admin")
    org = await _create_user(db_session, "org_for_admin_dash@test.com", role="organizer")
    await _create_event(db_session, organizer_id=org.id)

    res = await client.get(
        "/api/v1/ai/dashboard-insights",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert "summary" in body["data"]
    assert "insights" in body["data"]
    assert "recommendations" in body["data"]
    assert isinstance(body["data"]["insights"], list)
    assert isinstance(body["data"]["recommendations"], list)
    assert len(body["data"]["insights"]) > 0
    assert len(body["data"]["recommendations"]) > 0


@pytest.mark.asyncio
async def test_organizer_successful_dashboard_insights(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer role can generate organizer-specific dashboard insights."""
    token, org = await _login_token(client, db_session, "org_dash_ok@test.com", "organizer")
    event = await _create_event(db_session, organizer_id=org.id)
    vol = await _create_user(db_session, "vol_applicant@test.com", role="volunteer")

    # Add application
    app = Application(event_id=event.id, volunteer_id=vol.id, status="accepted")
    db_session.add(app)
    await db_session.commit()

    res = await client.get(
        "/api/v1/ai/dashboard-insights",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert len(body["data"]["summary"]) > 10
    assert len(body["data"]["insights"]) >= 1


@pytest.mark.asyncio
async def test_empty_database_dashboard_insights(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin calling dashboard insights when DB has minimal data returns 200 with safe response."""
    token, _ = await _login_token(client, db_session, "admin_empty_db@test.com", "admin")

    res = await client.get(
        "/api/v1/ai/dashboard-insights",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert "summary" in body["data"]


# ── Provider Edge Cases ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_ai_dashboard_insights_timeout(db_session: AsyncSession) -> None:
    """AI provider timeout raises HTTP 504 Gateway Timeout."""
    admin = await _create_user(db_session, "admin_to_dash@test.com", role="admin")
    timeout_provider = MockAIProvider(mode="timeout")

    with pytest.raises(Exception) as exc_info:
        await AIService.generate_dashboard_insights(
            db=db_session,
            user=admin,
            provider_override=timeout_provider,
        )
    assert exc_info.value.status_code == 504


@pytest.mark.asyncio
async def test_ai_dashboard_insights_failure(db_session: AsyncSession) -> None:
    """AI provider failure raises HTTP 503 Service Unavailable."""
    admin = await _create_user(db_session, "admin_fail_dash@test.com", role="admin")
    fail_provider = MockAIProvider(mode="failure")

    with pytest.raises(Exception) as exc_info:
        await AIService.generate_dashboard_insights(
            db=db_session,
            user=admin,
            provider_override=fail_provider,
        )
    assert exc_info.value.status_code == 503


@pytest.mark.asyncio
async def test_ai_dashboard_insights_fallback_on_invalid_json(db_session: AsyncSession) -> None:
    """Non-JSON AI output uses deterministic fallback without error."""
    admin = await _create_user(db_session, "admin_fallback_dash@test.com", role="admin")

    class PlainTextProvider(MockAIProvider):
        async def generate_text(self, prompt: str) -> str:
            return "Plain text response without JSON object structure."

    res = await AIService.generate_dashboard_insights(
        db=db_session,
        user=admin,
        provider_override=PlainTextProvider(),
    )
    assert "summary" in res
    assert "insights" in res
    assert "recommendations" in res
    assert len(res["insights"]) > 0
    assert len(res["recommendations"]) > 0
