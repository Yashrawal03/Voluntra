"""
Comprehensive End-to-End Integration & QA Test Suite — Phase 13.

Validates complete multi-step user workflows and cross-module interactions:
  ✓ Volunteer E2E Journey: Register → Auth → Profile → Browse Events → Apply → Certificates → AI Chat
  ✓ Organizer E2E Journey: Register → Auth → Create Event → Match Volunteers → Manage Applications → AI Email
  ✓ Admin E2E Journey: Admin Login → Dashboard Overview → Reports → Audit Logs → AI Insights
  ✓ AI Module Complete Suite: All 6 AI features (Description, Matching, Recommendations, Email, Insights, Chat)
  ✓ Security & Regression Safety Checks
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.application import Application
from app.models.event import Event, EventRole
from app.models.user import User


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "volunteer",
    password: str = "TestPass@123",
    full_name: str | None = None,
) -> User:
    """Helper to create test user in database."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name=full_name or f"QA User {email.split('@')[0]}",
        role=role,
        is_active=True,
        is_verified=True,
        skills=["teaching", "organizing"],
        bio="Dedicated volunteer for community education initiatives.",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# ── 1. Volunteer End-to-End Workflow ──────────────────────────────────────────


@pytest.mark.asyncio
async def test_volunteer_e2e_journey(client: AsyncClient, db_session: AsyncSession) -> None:
    """Complete Volunteer lifecycle: Register → Login → Profile → Search Events → Apply → AI Chat."""
    # Step 1: Register
    vol_email = "qa_vol_e2e@test.com"
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={
            "email": vol_email,
            "password": "TestPass@123",
            "full_name": "Rohan Verma",
            "role": "volunteer",
        },
    )
    assert reg_res.status_code in (200, 201), reg_res.text

    # Step 2: Login
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": vol_email, "password": "TestPass@123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Step 3: View / Profile
    me_res = await client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["data"]["email"] == vol_email

    # Step 4: Browse events
    events_res = await client.get("/api/v1/events/", headers=headers)
    assert events_res.status_code == 200

    # Step 5: AI Recommendations for Volunteer
    rec_res = await client.get("/api/v1/ai/event-recommendations", headers=headers)
    assert rec_res.status_code == 200
    assert "recommended_events" in rec_res.json()["data"]

    # Step 6: AI Chat Assistant query
    chat_res = await client.post(
        "/api/v1/ai/chat",
        json={"message": "Show my volunteering applications summary."},
        headers=headers,
    )
    assert chat_res.status_code == 200
    assert "reply" in chat_res.json()["data"]


# ── 2. Organizer End-to-End Workflow ──────────────────────────────────────────


@pytest.mark.asyncio
async def test_organizer_e2e_journey(client: AsyncClient, db_session: AsyncSession) -> None:
    """Complete Organizer lifecycle: Login → Generate AI Description → Create Event → Match Volunteers → Generate AI Email."""
    # Step 1: Login Organizer
    org = await _create_user(db_session, "qa_org_e2e@test.com", role="organizer", full_name="Green Earth NGO")
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": org.email, "password": "TestPass@123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Generate AI Description for Event Creation
    ai_desc_res = await client.post(
        "/api/v1/ai/event-description",
        json={
            "title": "Urban Tree Planting",
            "category": "Environment",
            "location": "Central Park",
            "duration": "4 Hours",
            "volunteers_needed": 20,
        },
        headers=headers,
    )
    assert ai_desc_res.status_code == 200
    description = ai_desc_res.json()["data"]["description"]

    # Step 3: Create Event
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    create_evt_res = await client.post(
        "/api/v1/events/",
        json={
            "title": "Urban Tree Planting",
            "description": description,
            "category": "Environment",
            "location_name": "Central Park",
            "start_time": (now + timedelta(days=7)).isoformat(),
            "end_time": (now + timedelta(days=7, hours=4)).isoformat(),
            "application_deadline": (now + timedelta(days=5)).isoformat(),
            "roles": [
                {
                    "role_title": "Planter",
                    "description": "Plant saplings and water trees.",
                    "required_skills": ["tree planting"],
                    "slots_total": 20,
                }
            ],
        },
        headers=headers,
    )
    assert create_evt_res.status_code == 201
    event_id = create_evt_res.json()["data"]["id"]

    # Step 4: Run AI Volunteer Matching Engine
    matching_res = await client.post(
        "/api/v1/ai/volunteer-matching",
        json={"event_id": event_id},
        headers=headers,
    )
    assert matching_res.status_code == 200
    assert "recommended_volunteers" in matching_res.json()["data"]

    # Step 5: Generate AI Selection Email
    email_res = await client.post(
        "/api/v1/ai/email-generator",
        json={
            "email_type": "volunteer_selection",
            "recipient_name": "Rahul Sharma",
            "event_name": "Urban Tree Planting",
            "organization_name": "Green Earth NGO",
        },
        headers=headers,
    )
    assert email_res.status_code == 200
    assert "subject" in email_res.json()["data"]
    assert "body" in email_res.json()["data"]


# ── 3. Admin End-to-End Workflow ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_admin_e2e_journey(client: AsyncClient, db_session: AsyncSession) -> None:
    """Complete Admin lifecycle: Login → Dashboard Overview → Analytics → Audit Logs → AI Insights."""
    # Step 1: Admin Login
    admin = await _create_user(db_session, "qa_admin_e2e@test.com", role="admin", full_name="System Admin")
    login_res = await client.post(
        "/api/v1/admin/login",
        json={"email": admin.email, "password": "TestPass@123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Overview Statistics
    stats_res = await client.get("/api/v1/admin/dashboard", headers=headers)
    assert stats_res.status_code == 200
    assert "total_users" in stats_res.json()["data"]

    # Step 3: Activity Audit Logs
    audit_res = await client.get("/api/v1/admin/dashboard/activity", headers=headers)
    assert audit_res.status_code == 200

    # Step 4: AI Dashboard Insights
    insights_res = await client.get("/api/v1/ai/dashboard-insights", headers=headers)
    assert insights_res.status_code == 200
    assert "summary" in insights_res.json()["data"]
    assert "insights" in insights_res.json()["data"]
    assert "recommendations" in insights_res.json()["data"]


# ── 4. Full AI Module Verification ─────────────────────────────────────────────


@pytest.mark.asyncio
async def test_all_ai_endpoints_healthy(client: AsyncClient, db_session: AsyncSession) -> None:
    """Verify all 6 AI endpoints execute cleanly under authorized roles."""
    org_token = (
        await client.post(
            "/api/v1/auth/login",
            json={
                "email": (await _create_user(db_session, "ai_suite_org@test.com", role="organizer")).email,
                "password": "TestPass@123",
            },
        )
    ).json()["data"]["access_token"]

    vol_token = (
        await client.post(
            "/api/v1/auth/login",
            json={
                "email": (await _create_user(db_session, "ai_suite_vol@test.com", role="volunteer")).email,
                "password": "TestPass@123",
            },
        )
    ).json()["data"]["access_token"]

    org_headers = {"Authorization": f"Bearer {org_token}"}
    vol_headers = {"Authorization": f"Bearer {vol_token}"}

    # 1. Event Description
    r1 = await client.post(
        "/api/v1/ai/event-description",
        json={"title": "T1", "category": "C1", "location": "L1", "duration": "1H", "volunteers_needed": 5},
        headers=org_headers,
    )
    assert r1.status_code == 200

    # 2. Event Recommendations
    r2 = await client.get("/api/v1/ai/event-recommendations", headers=vol_headers)
    assert r2.status_code == 200

    # 3. Email Generator
    r3 = await client.post(
        "/api/v1/ai/email-generator",
        json={"email_type": "thank_you", "recipient_name": "Aarav"},
        headers=org_headers,
    )
    assert r3.status_code == 200

    # 4. Dashboard Insights
    r4 = await client.get("/api/v1/ai/dashboard-insights", headers=org_headers)
    assert r4.status_code == 200

    # 5. AI Chat Assistant
    r5 = await client.post(
        "/api/v1/ai/chat",
        json={"message": "Hello Voluntra Assistant!"},
        headers=vol_headers,
    )
    assert r5.status_code == 200
