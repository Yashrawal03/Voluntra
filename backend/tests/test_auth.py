"""
Tests for authentication and user account lifecycle.
"""

import pytest
from httpx import AsyncClient
import time
from jose import jwt

@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.core.config import settings
    monkeypatch.setattr(settings, "REQUIRE_EMAIL_VERIFICATION_LOGIN", False)
    # 1. Register
    reg_payload = {
        "email": "volunteer@test.com",
        "password": "SecurePassword123!",
        "full_name": "Test Volunteer",
        "role": "volunteer",
    }
    reg_res = await client.post("/api/v1/auth/register", json=reg_payload)
    assert reg_res.status_code == 201
    assert reg_res.json()["success"] is True
    assert reg_res.json()["data"]["email"] == "volunteer@test.com"

    # 2. Duplicate registration fails
    dup_res = await client.post("/api/v1/auth/register", json=reg_payload)
    assert dup_res.status_code == 409

    # 3. Login
    login_payload = {
        "email": "volunteer@test.com",
        "password": "SecurePassword123!",
    }
    login_res = await client.post("/api/v1/auth/login", json=login_payload)
    assert login_res.status_code == 200
    token_data = login_res.json()["data"]
    assert "access_token" in token_data
    assert "refresh_token" in token_data

    # 4. Access protected route /me
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    me_res = await client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["data"]["email"] == "volunteer@test.com"

    # 5. Refresh token
    refresh_res = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": token_data["refresh_token"]},
    )
    assert refresh_res.status_code == 200
    assert "access_token" in refresh_res.json()["data"]


@pytest.mark.asyncio
async def test_email_verification_full_flow(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.core.config import settings
    from app.services.email import EmailService
    monkeypatch.setattr(settings, "REQUIRE_EMAIL_VERIFICATION_LOGIN", True)

    email_sent = []
    async def mock_send_email(email: str, token: str):
        email_sent.append((email, token))

    monkeypatch.setattr(EmailService, "send_verification_email", mock_send_email)

    # 1. Registration creates unverified user
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "unverified@test.com",
            "password": "SecurePassword123!",
            "full_name": "Unverified User",
        },
    )
    assert reg_res.status_code == 201

    # 2. Verification email dispatch
    assert len(email_sent) == 1
    assert email_sent[0][0] == "unverified@test.com"
    first_token = email_sent[0][1]

    # 7. Unverified login rejected
    login_res = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "unverified@test.com",
            "password": "SecurePassword123!",
        },
    )
    assert login_res.status_code == 403
    assert login_res.json()["error"]["code"] == "EMAIL_NOT_VERIFIED"

    # 4. Invalid token
    verify_res_inv = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": "invalid.token.here"},
    )
    assert verify_res_inv.status_code == 401

    # 5. Expired token
    expired_payload = {"sub": "unverified@test.com", "type": "verification", "exp": int(time.time()) - 1000}
    expired_token = jwt.encode(expired_payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    verify_res_exp = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": expired_token},
    )
    assert verify_res_exp.status_code == 401

    # 9. Resend verification
    resend_res = await client.post(
        "/api/v1/auth/resend-verification",
        json={"email": "unverified@test.com"},
    )
    assert resend_res.status_code == 200
    assert len(email_sent) == 2
    second_token = email_sent[1][1]
    assert first_token != second_token

    # 3. Valid verification (using second token)
    verify_res = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": second_token},
    )
    assert verify_res.status_code == 200
    assert verify_res.json()["success"] is True

    # 6. Already-used token / 10. Already verified behavior
    # Trying to verify again with the same token
    verify_res_again = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": second_token},
    )
    assert verify_res_again.status_code == 200
    assert "already verified" in verify_res_again.json()["message"].lower()

    # Resend should not send email if already verified
    resend_res_again = await client.post(
        "/api/v1/auth/resend-verification",
        json={"email": "unverified@test.com"},
    )
    assert resend_res_again.status_code == 200
    assert len(email_sent) == 2  # still 2

    # 8. Verified login succeeds
    login_res2 = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "unverified@test.com",
            "password": "SecurePassword123!",
        },
    )
    assert login_res2.status_code == 200
    assert "access_token" in login_res2.json()["data"]


@pytest.mark.asyncio
async def test_google_auth_invalid_code(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    import httpx

    class MockResponse:
        def __init__(self, json_data, status_code=400):
            self._json_data = json_data
            self.status_code = status_code
        def json(self):
            return self._json_data

    original_post = httpx.AsyncClient.post
    async def mock_post(self, url, *args, **kwargs):
        if "googleapis.com" in str(url):
            return MockResponse({"error": "invalid_grant"}, status_code=400)
        return await original_post(self, url, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    res = await client.post(
        "/api/v1/auth/google",
        json={"code": "invalid_code", "redirect_uri": "http://localhost"},
    )
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "AUTH_ERROR"


@pytest.mark.asyncio
async def test_google_auth_new_user(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    import httpx

    class MockResponse:
        def __init__(self, json_data, status_code=200):
            self._json_data = json_data
            self.status_code = status_code
        def json(self):
            return self._json_data

    original_post = httpx.AsyncClient.post
    async def mock_post(self, url, *args, **kwargs):
        if "googleapis.com" in str(url):
            return MockResponse({"access_token": "fake_google_token"})
        return await original_post(self, url, *args, **kwargs)

    original_get = httpx.AsyncClient.get
    async def mock_get(self, url, *args, **kwargs):
        if "googleapis.com" in str(url):
            return MockResponse({"email": "new_google_user@test.com", "name": "New Google User", "verified_email": True})
        return await original_get(self, url, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)
    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    res = await client.post(
        "/api/v1/auth/google",
        json={"code": "valid_code", "redirect_uri": "http://localhost"},
    )
    assert res.status_code == 200
    assert "access_token" in res.json()["data"]
    assert "refresh_token" in res.json()["data"]


@pytest.mark.asyncio
async def test_google_auth_existing_user(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    import httpx

    # 1. Register a user normally first
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "existing_google@test.com",
            "password": "SecurePassword123!",
            "full_name": "Existing User",
            "role": "volunteer"
        },
    )

    class MockResponse:
        def __init__(self, json_data, status_code=200):
            self._json_data = json_data
            self.status_code = status_code
        def json(self):
            return self._json_data

    original_post = httpx.AsyncClient.post
    async def mock_post(self, url, *args, **kwargs):
        if "googleapis.com" in str(url):
            return MockResponse({"access_token": "fake_google_token"})
        return await original_post(self, url, *args, **kwargs)

    original_get = httpx.AsyncClient.get
    async def mock_get(self, url, *args, **kwargs):
        if "googleapis.com" in str(url):
            return MockResponse({"email": "existing_google@test.com", "name": "Existing User updated", "verified_email": True})
        return await original_get(self, url, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)
    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    # 2. Login with Google using the same email
    res = await client.post(
        "/api/v1/auth/google",
        json={"code": "valid_code", "redirect_uri": "http://localhost"},
    )
    assert res.status_code == 200
    assert "access_token" in res.json()["data"]
