"""
Tests for Voluntra v1.1 Enhancement — Digital Volunteer ID Card.

Covers:
  ✓ Volunteer can view own digital ID card (200 OK)
  ✓ Masked email & phone number privacy verification
  ✓ Badge calculation based on completed applications
  ✓ Volunteer ID auto-generation format (VOL-YYYY-000001)
  ✓ Unverified volunteer ID card request (403 Forbidden)
  ✓ Organizer cannot access volunteer ID card (403 Forbidden)
  ✓ Admin can view selected volunteer's ID card (200 OK)
  ✓ Admin requesting non-existent volunteer ID card (404 Not Found)
  ✓ Public verification endpoint (GET /api/v1/verify/:volunteerId) returns safe data without sensitive fields
  ✓ Unauthenticated access control to private endpoints (401 Unauthorized)
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.models.application import Application
from app.models.event import Event, EventRole
from app.models.user import User
from app.services.volunteer_id_card import VolunteerIDCardService


async def _create_user(
    db: AsyncSession,
    email: str,
    role: str = "volunteer",
    is_verified: bool = True,
    is_active: bool = True,
    phone: str | None = "+91 9876543210",
    full_name: str | None = None,
) -> User:
    """Helper to insert test user into database."""
    user = User(
        email=email.lower(),
        hashed_password=get_password_hash("TestPass@123"),
        full_name=full_name or f"ID User {email.split('@')[0]}",
        phone=phone,
        role=role,
        is_active=is_active,
        is_verified=is_verified,
        profile_image_url="https://voluntra.com/photos/avatar.jpg",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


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


# ── 1. Unit Tests for Masking & Badge Logic ────────────────────────────────────


def test_email_masking_format() -> None:
    """mask_email must mask local part while preserving domain."""
    assert VolunteerIDCardService.mask_email("yash@gmail.com") == "ya***@gmail.com"
    assert VolunteerIDCardService.mask_email("ab@gmail.com") == "ab***@gmail.com"
    assert VolunteerIDCardService.mask_email("a@test.com") == "a***@test.com"


def test_phone_masking_format() -> None:
    """mask_phone must mask middle digits while preserving country code & trailing digits."""
    masked = VolunteerIDCardService.mask_phone("+91 9876543210")
    assert masked is not None
    assert "+91 9" in masked
    assert "10" in masked
    assert "*" in masked
    assert VolunteerIDCardService.mask_phone(None) is None


def test_badge_calculation_tiers() -> None:
    """calculate_badge must map completed count to Bronze, Silver, Gold, Platinum."""
    assert VolunteerIDCardService.calculate_badge(0) == "Bronze"
    assert VolunteerIDCardService.calculate_badge(2) == "Bronze"
    assert VolunteerIDCardService.calculate_badge(3) == "Silver"
    assert VolunteerIDCardService.calculate_badge(7) == "Silver"
    assert VolunteerIDCardService.calculate_badge(8) == "Gold"
    assert VolunteerIDCardService.calculate_badge(15) == "Gold"
    assert VolunteerIDCardService.calculate_badge(16) == "Platinum"


# ── 2. Volunteer ID Card Endpoint Tests ─────────────────────────────────────────


@pytest.mark.asyncio
async def test_volunteer_get_own_id_card_success(client: AsyncClient, db_session: AsyncSession) -> None:
    """Verified volunteer can fetch their own digital ID card."""
    token, user = await _login_token(client, db_session, "vol_card_owner@test.com", "volunteer")
    res = await client.get(
        "/api/v1/volunteer/id-card",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["success"] is True
    data = body["data"]

    assert data["volunteer_id"].startswith("VOL-")
    assert data["full_name"] == user.full_name
    assert "ya***@test.com" in data["email"] or "vo***@test.com" in data["email"]
    assert "*" in data["phone"]
    assert data["role"] == "Volunteer"
    assert data["status"] == "Verified"
    assert data["badge"] == "Bronze"
    assert "https://voluntra.com/verify/" in data["qr_code_url"]


@pytest.mark.asyncio
async def test_unverified_volunteer_id_card_forbidden(client: AsyncClient, db_session: AsyncSession) -> None:
    """Unverified volunteer receives 403 Forbidden when requesting ID card."""
    unverified_vol = await _create_user(
        db_session, "unverified_vol_card@test.com", role="volunteer", is_verified=False
    )
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": unverified_vol.email, "password": "TestPass@123"},
    )
    token = login_res.json()["data"]["access_token"]

    res = await client.get(
        "/api/v1/volunteer/id-card",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403
    assert "verified" in res.json()["error"]["message"].lower()


@pytest.mark.asyncio
async def test_organizer_access_volunteer_id_card_forbidden(client: AsyncClient, db_session: AsyncSession) -> None:
    """Organizer receives 403 Forbidden on volunteer ID card endpoint."""
    token, _ = await _login_token(client, db_session, "org_try_vol_card@test.com", "organizer")
    res = await client.get(
        "/api/v1/volunteer/id-card",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_unauthenticated_id_card_unauthorized(client: AsyncClient) -> None:
    """Unauthenticated call to volunteer ID card returns 401 Unauthorized."""
    res = await client.get("/api/v1/volunteer/id-card")
    assert res.status_code == 401


# ── 3. Admin View Volunteer ID Card Endpoint Tests ──────────────────────────────


@pytest.mark.asyncio
async def test_admin_view_volunteer_id_card_success(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin can view any verified volunteer's digital ID card."""
    admin_token, _ = await _login_token(client, db_session, "admin_view_card@test.com", "admin")
    target_vol = await _create_user(db_session, "target_vol_card@test.com", role="volunteer", is_verified=True)

    res = await client.get(
        f"/api/v1/admin/volunteers/{target_vol.id}/id-card",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["data"]["full_name"] == target_vol.full_name


@pytest.mark.asyncio
async def test_admin_view_nonexistent_volunteer_card(client: AsyncClient, db_session: AsyncSession) -> None:
    """Admin requesting non-existent volunteer ID card returns 404 Not Found."""
    admin_token, _ = await _login_token(client, db_session, "admin_notfound_card@test.com", "admin")
    res = await client.get(
        "/api/v1/admin/volunteers/00000000-0000-0000-0000-000000000000/id-card",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status_code == 404


# ── 4. Public Verification Endpoint Tests ──────────────────────────────────────


@pytest.mark.asyncio
async def test_public_verify_volunteer_id_success(client: AsyncClient, db_session: AsyncSession) -> None:
    """Public verification endpoint returns safe volunteer information without sensitive email/phone."""
    volunteer = await _create_user(db_session, "public_verify_vol@test.com", role="volunteer", is_verified=True)
    card_id = await VolunteerIDCardService.get_or_generate_volunteer_id(db_session, volunteer)

    res = await client.get(f"/api/v1/verify/{card_id}")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    data = body["data"]

    assert data["volunteer_id"] == card_id
    assert data["full_name"] == volunteer.full_name
    assert data["role"] == "Volunteer"
    assert data["status"] == "Verified"
    assert "badge" in data
    # Ensure sensitive fields are completely absent in public verification response
    assert "email" not in data
    assert "phone" not in data


@pytest.mark.asyncio
async def test_public_verify_invalid_volunteer_id(client: AsyncClient) -> None:
    """Public verification for non-existent volunteer card ID returns 404 Not Found."""
    res = await client.get("/api/v1/verify/VOL-2026-999999")
    assert res.status_code == 404
