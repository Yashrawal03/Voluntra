"""
Tests for Admin Authentication and RBAC.

Covers:
  - Admin access to /admin/me and /admin/dashboard
  - Volunteer denied (403)
  - Organizer denied (403)
  - Unauthenticated denied (401)
  - Dashboard response structure and values
  - POST /admin/login: success, wrong password, non-admin role, invalid email
  - Admin JWT grants access to protected admin routes
"""

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _register_and_login(client: AsyncClient, email: str, role: str) -> str:
    """Register a user and return their access token."""
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword123!",
            "full_name": f"Test {role.capitalize()}",
            "role": role,
        },
    )
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    return login_res.json()["data"]["access_token"]


async def _make_admin(client: AsyncClient, db_session: AsyncSession, email: str) -> str:
    """Register a volunteer and promote them to admin via direct DB update, then return their token."""
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword123!",
            "full_name": "Admin User",
            "role": "volunteer",
        },
    )

    # Promote to admin directly in the test database session
    result = await db_session.execute(select(User).where(User.email == email))
    user = result.scalar_one()
    user.role = "admin"
    await db_session.commit()

    # Login — the JWT will encode the stored role at login time
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "SecurePassword123!"},
    )
    return login_res.json()["data"]["access_token"]


# ---------------------------------------------------------------------------
# RBAC — 401 Unauthenticated
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_admin_me_requires_authentication(client: AsyncClient) -> None:
    """Unauthenticated request to /admin/me must return 401."""
    res = await client.get("/api/v1/admin/me")
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_admin_dashboard_requires_authentication(client: AsyncClient) -> None:
    """Unauthenticated request to /admin/dashboard must return 401."""
    res = await client.get("/api/v1/admin/dashboard")
    assert res.status_code == 401


# ---------------------------------------------------------------------------
# RBAC — 403 Forbidden for non-admins
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_volunteer_denied_admin_me(client: AsyncClient) -> None:
    """A volunteer must receive 403 when accessing /admin/me."""
    token = await _register_and_login(client, "vol_admin_test@test.com", "volunteer")
    res = await client.get(
        "/api/v1/admin/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


@pytest.mark.asyncio
async def test_organizer_denied_admin_me(client: AsyncClient) -> None:
    """An organizer must receive 403 when accessing /admin/me."""
    token = await _register_and_login(client, "org_admin_test@test.com", "organizer")
    res = await client.get(
        "/api/v1/admin/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


@pytest.mark.asyncio
async def test_volunteer_denied_dashboard(client: AsyncClient) -> None:
    """A volunteer must receive 403 when accessing /admin/dashboard."""
    token = await _register_and_login(client, "vol_dash_test@test.com", "volunteer")
    res = await client.get(
        "/api/v1/admin/dashboard", headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


@pytest.mark.asyncio
async def test_organizer_denied_dashboard(client: AsyncClient) -> None:
    """An organizer must receive 403 when accessing /admin/dashboard."""
    token = await _register_and_login(client, "org_dash_test@test.com", "organizer")
    res = await client.get(
        "/api/v1/admin/dashboard", headers={"Authorization": f"Bearer {token}"}
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "INSUFFICIENT_PERMISSIONS"


# ---------------------------------------------------------------------------
# Admin access — 200 OK
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_admin_me_returns_profile(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """An admin must successfully access /admin/me and receive their profile."""
    admin_token = await _make_admin(client, db_session, "real_admin@test.com")
    headers = {"Authorization": f"Bearer {admin_token}"}

    res = await client.get("/api/v1/admin/me", headers=headers)
    assert res.status_code == 200

    data = res.json()
    assert data["success"] is True

    profile = data["data"]
    assert profile["email"] == "real_admin@test.com"
    assert profile["role"] == "admin"
    # Ensure sensitive fields are NOT returned
    assert "hashed_password" not in profile
    # Verify all expected fields are present
    for field in ("id", "email", "full_name", "role", "created_at"):
        assert field in profile, f"Missing field: {field}"


@pytest.mark.asyncio
async def test_admin_dashboard_returns_stats(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Admin dashboard must return a well-structured statistics object with all required keys."""
    admin_token = await _make_admin(client, db_session, "dashboard_admin@test.com")
    headers = {"Authorization": f"Bearer {admin_token}"}

    res = await client.get("/api/v1/admin/dashboard", headers=headers)
    assert res.status_code == 200

    data = res.json()
    assert data["success"] is True

    stats = data["data"]
    required_keys = [
        "total_users",
        "total_volunteers",
        "total_organizers",
        "total_admins",
        "active_events",
        "published_events",
        "draft_events",
        "applications",
        "accepted_applications",
        "rejected_applications",
        "pending_applications",
        "certificates_issued",
        "notifications_sent",
    ]
    for key in required_keys:
        assert key in stats, f"Missing dashboard key: {key}"
        assert isinstance(stats[key], int), f"Expected int for '{key}', got {type(stats[key])}"

    # The admin we just created must be counted
    assert stats["total_users"] >= 1
    assert stats["total_admins"] >= 1
    # No negative values
    for key in required_keys:
        assert stats[key] >= 0, f"Negative value for '{key}': {stats[key]}"


# ---------------------------------------------------------------------------
# POST /admin/login — dedicated admin login endpoint
# ---------------------------------------------------------------------------


async def _create_admin_in_db(
    db_session: AsyncSession,
    email: str = "admin_login_test@test.com",
    password: str = "AdminPass@123",
) -> None:
    """Insert an admin user directly into the test database (bypasses public register)."""
    from app.core.security import get_password_hash

    admin = User(
        email=email.lower(),
        hashed_password=get_password_hash(password),
        full_name="Test Admin",
        role="admin",
        is_active=True,
        is_verified=True,
    )
    db_session.add(admin)
    await db_session.commit()


@pytest.mark.asyncio
async def test_admin_login_success(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Admin login with correct credentials must return 200 with JWT tokens."""
    email = "admin_success@test.com"
    password = "AdminPass@123"
    await _create_admin_in_db(db_session, email, password)

    res = await client.post(
        "/api/v1/admin/login",
        json={"email": email, "password": password},
    )
    assert res.status_code == 200

    body = res.json()
    assert body["success"] is True
    assert body["message"] == "Admin login successful."

    data = body["data"]
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert isinstance(data["expires_in"], int) and data["expires_in"] > 0


@pytest.mark.asyncio
async def test_admin_login_wrong_password(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Admin login with wrong password must return 401 INVALID_CREDENTIALS."""
    email = "admin_wrongpw@test.com"
    await _create_admin_in_db(db_session, email, "CorrectPass@123")

    res = await client.post(
        "/api/v1/admin/login",
        json={"email": email, "password": "WrongPassword!"},
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_admin_login_invalid_email(client: AsyncClient) -> None:
    """Admin login with a non-existent email must return 401 INVALID_CREDENTIALS."""
    res = await client.post(
        "/api/v1/admin/login",
        json={"email": "nobody@test.com", "password": "AnyPassword@1"},
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_CREDENTIALS"


@pytest.mark.asyncio
async def test_admin_login_volunteer_denied(client: AsyncClient) -> None:
    """A volunteer account must receive 403 ADMIN_ACCESS_DENIED on admin login."""
    # Register a volunteer through the public endpoint
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "vol_admin_login@test.com",
            "password": "VolPass@123",
            "full_name": "Vol User",
            "role": "volunteer",
        },
    )

    res = await client.post(
        "/api/v1/admin/login",
        json={"email": "vol_admin_login@test.com", "password": "VolPass@123"},
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "ADMIN_ACCESS_DENIED"


@pytest.mark.asyncio
async def test_admin_login_organizer_denied(client: AsyncClient) -> None:
    """An organizer account must receive 403 ADMIN_ACCESS_DENIED on admin login."""
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "org_admin_login@test.com",
            "password": "OrgPass@123",
            "full_name": "Org User",
            "role": "organizer",
        },
    )

    res = await client.post(
        "/api/v1/admin/login",
        json={"email": "org_admin_login@test.com", "password": "OrgPass@123"},
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "ADMIN_ACCESS_DENIED"


@pytest.mark.asyncio
async def test_admin_jwt_accesses_admin_me(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """JWT obtained via /admin/login must grant access to GET /admin/me."""
    email = "admin_jwt_me@test.com"
    password = "AdminPass@123"
    await _create_admin_in_db(db_session, email, password)

    login_res = await client.post(
        "/api/v1/admin/login",
        json={"email": email, "password": password},
    )
    assert login_res.status_code == 200
    token = login_res.json()["data"]["access_token"]

    me_res = await client.get(
        "/api/v1/admin/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me_res.status_code == 200
    profile = me_res.json()["data"]
    assert profile["email"] == email
    assert profile["role"] == "admin"


@pytest.mark.asyncio
async def test_admin_jwt_accesses_dashboard(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """JWT obtained via /admin/login must grant access to GET /admin/dashboard."""
    email = "admin_jwt_dash@test.com"
    password = "AdminPass@123"
    await _create_admin_in_db(db_session, email, password)

    login_res = await client.post(
        "/api/v1/admin/login",
        json={"email": email, "password": password},
    )
    assert login_res.status_code == 200
    token = login_res.json()["data"]["access_token"]

    dash_res = await client.get(
        "/api/v1/admin/dashboard", headers={"Authorization": f"Bearer {token}"}
    )
    assert dash_res.status_code == 200
    assert dash_res.json()["success"] is True
    stats = dash_res.json()["data"]
    assert stats["total_admins"] >= 1
