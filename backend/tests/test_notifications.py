"""
Tests for the Notifications module.
"""

import pytest
from httpx import AsyncClient


@pytest.fixture
async def authenticated_user_token(client: AsyncClient) -> str:
    """Register and login a user, returning their access token."""
    reg_payload = {
        "email": "notif_user@test.com",
        "password": "SecurePassword123!",
        "full_name": "Notification User",
        "role": "volunteer",
    }
    await client.post("/api/v1/auth/register", json=reg_payload)
    login_res = await client.post("/api/v1/auth/login", json={"email": reg_payload["email"], "password": reg_payload["password"]})
    return login_res.json()["data"]["access_token"]


@pytest.mark.asyncio
async def test_notifications_lifecycle(client: AsyncClient, authenticated_user_token: str) -> None:
    headers = {"Authorization": f"Bearer {authenticated_user_token}"}

    # 1. Check unread count (should be 0 initially)
    count_res = await client.get("/api/v1/notifications/unread-count", headers=headers)
    assert count_res.status_code == 200
    assert count_res.json()["data"]["count"] == 0

    # 2. Trigger a notification by updating the user profile
    update_res = await client.patch("/api/v1/users/me", json={"bio": "Updated bio"}, headers=headers)
    assert update_res.status_code == 200

    # 3. Check unread count (should be 1)
    count_res2 = await client.get("/api/v1/notifications/unread-count", headers=headers)
    assert count_res2.status_code == 200
    assert count_res2.json()["data"]["count"] == 1

    # 4. List notifications
    list_res = await client.get("/api/v1/notifications", headers=headers)
    assert list_res.status_code == 200
    notifications = list_res.json()["data"]
    assert len(notifications) == 1

    notif_id = notifications[0]["id"]
    assert notifications[0]["type"] == "system"
    assert notifications[0]["title"] == "Profile Updated"
    assert notifications[0]["is_read"] is False

    # 5. Mark specific notification as read
    read_res = await client.patch(f"/api/v1/notifications/{notif_id}/read", headers=headers)
    assert read_res.status_code == 200
    assert read_res.json()["data"]["is_read"] is True

    # 6. Unread count should be 0 again
    count_res3 = await client.get("/api/v1/notifications/unread-count", headers=headers)
    assert count_res3.json()["data"]["count"] == 0

    # 7. Delete the notification
    del_res = await client.delete(f"/api/v1/notifications/{notif_id}", headers=headers)
    assert del_res.status_code == 200

    # 8. List should be empty
    list_res2 = await client.get("/api/v1/notifications", headers=headers)
    assert len(list_res2.json()["data"]) == 0

    # 9. Trigger two updates to test read-all
    await client.patch("/api/v1/users/me", json={"bio": "Updated bio 2"}, headers=headers)
    await client.patch("/api/v1/users/me", json={"bio": "Updated bio 3"}, headers=headers)

    count_res4 = await client.get("/api/v1/notifications/unread-count", headers=headers)
    assert count_res4.json()["data"]["count"] == 2

    # Mark all read
    read_all_res = await client.patch("/api/v1/notifications/read-all", headers=headers)
    assert read_all_res.status_code == 200

    count_res5 = await client.get("/api/v1/notifications/unread-count", headers=headers)
    assert count_res5.json()["data"]["count"] == 0
