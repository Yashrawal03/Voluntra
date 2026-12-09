"""
Tests for user management API endpoints.
"""

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.user import User
import pytest

@pytest.fixture
async def authenticated_user_token(client: AsyncClient) -> str:
    reg_payload = {
        "email": "test_user@test.com",
        "password": "SecurePassword123!",
        "full_name": "Test User",
        "role": "volunteer",
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_res = await client.post("/api/v1/auth/login", json={"email": reg_payload["email"], "password": reg_payload["password"]})
    return login_res.json()["data"]["access_token"]


@pytest.mark.asyncio
async def test_update_my_profile_success(
    client: AsyncClient,
    authenticated_user_token: str,
    db_session: AsyncSession,
) -> None:
    # Get the user ID from the token (we assume the fixture creates a specific user)
    # Actually, we can fetch the user details using the auth token first, or just hit the update endpoint
    
    headers = {"Authorization": f"Bearer {authenticated_user_token}"}
    payload = {
        "full_name": "Updated Name",
        "phone": "9998887777",
        "bio": "New bio",
        "skills": ["Python", "FastAPI"]
    }
    
    response = await client.patch("/api/v1/users/me", headers=headers, json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["full_name"] == "Updated Name"
    assert data["data"]["phone"] == "9998887777"
    assert data["data"]["bio"] == "New bio"
    assert "Python" in data["data"]["skills"]

    # Verify persistence in DB
    user_id = data["data"]["id"]
    result = await db_session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    assert user.full_name == "Updated Name"
    assert user.phone == "9998887777"
    assert user.bio == "New bio"

@pytest.mark.asyncio
async def test_update_my_profile_unauthenticated(client: AsyncClient) -> None:
    payload = {"full_name": "Hacker"}
    response = await client.patch("/api/v1/users/me", json=payload)
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_update_my_profile_protected_fields(
    client: AsyncClient,
    authenticated_user_token: str,
) -> None:
    headers = {"Authorization": f"Bearer {authenticated_user_token}"}
    payload = {
        "role": "admin",
        "trust_score": 100,
        "is_verified": True
    }
    
    response = await client.patch("/api/v1/users/me", headers=headers, json=payload)
    # The Pydantic model UserUpdate shouldn't allow these, they will either be ignored or cause 422
    # If pydantic ignores them (exclude_unset=True but they are not in schema), let's just check the response
    # wait, UserUpdate schema doesn't have role, trust_score, etc.
    # By default, pydantic ignores extra fields unless extra='forbid'
    
    # We just want to make sure the role hasn't changed.
    response2 = await client.patch("/api/v1/users/me", headers=headers, json={"full_name": "Test"})
    assert response2.status_code == 200
    assert response2.json()["data"]["role"] != "admin"
