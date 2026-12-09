"""
Tests for application submission, status updates, and volunteer rating.
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_application_workflow(client: AsyncClient) -> None:
    # 1. Register organizer and create event
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "org_app@test.com",
            "password": "Password123!",
            "full_name": "Org App",
            "role": "organizer",
        },
    )
    org_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "org_app@test.com", "password": "Password123!"},
    )
    org_token = org_login.json()["data"]["access_token"]
    org_headers = {"Authorization": f"Bearer {org_token}"}

    now = datetime.now(timezone.utc)

    event_res = await client.post(
        "/api/v1/events/",
        headers=org_headers,
        json={
            "title": "Tree Plantation Drive",
            "description": "Planting native trees in urban areas.",
            "category": "Environment",
            "location_name": "Cubbon Park, Bengaluru",
            "start_time": (now + timedelta(days=10)).isoformat(),
            "end_time": (now + timedelta(days=10, hours=5)).isoformat(),
            "application_deadline": (now + timedelta(days=8)).isoformat(),
            "roles": [
                {
                    "role_title": "Planter",
                    "slots_total": 5,
                }
            ],
        },
    )
    event_data = event_res.json()["data"]
    event_id = event_data["id"]
    role_id = event_data["roles"][0]["id"]

    # 2. Register volunteer
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "vol_app@test.com",
            "password": "Password123!",
            "full_name": "Volunteer One",
            "role": "volunteer",
        },
    )
    vol_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "vol_app@test.com", "password": "Password123!"},
    )
    vol_token = vol_login.json()["data"]["access_token"]
    vol_headers = {"Authorization": f"Bearer {vol_token}"}

    # 3. Submit application
    app_res = await client.post(
        "/api/v1/applications/",
        headers=vol_headers,
        json={
            "event_id": event_id,
            "role_id": role_id,
            "motivation_statement": "I love planting trees and protecting local ecosystems.",
        },
    )
    assert app_res.status_code == 201
    app_id = app_res.json()["data"]["id"]

    # 4. List volunteer's applications
    my_res = await client.get("/api/v1/applications/my", headers=vol_headers)
    assert my_res.status_code == 200
    assert len(my_res.json()["data"]) == 1

    # 4b. Organizer lists applications for event
    event_apps_res = await client.get(f"/api/v1/applications/event/{event_id}", headers=org_headers)
    assert event_apps_res.status_code == 200
    assert len(event_apps_res.json()["data"]) == 1

    # 5. Organizer updates status to accepted

    status_res = await client.patch(
        f"/api/v1/applications/{app_id}/status",
        headers=org_headers,
        json={"status": "accepted"},
    )
    assert status_res.status_code == 200
    assert status_res.json()["data"]["status"] == "accepted"

    # 6. Organizer rates application
    rate_res = await client.post(
        f"/api/v1/applications/{app_id}/rate",
        headers=org_headers,
        json={"rating": 5.0, "feedback": "Outstanding enthusiasm and dedication!"},
    )
    assert rate_res.status_code == 200
    assert rate_res.json()["data"]["rating"] == 5.0
