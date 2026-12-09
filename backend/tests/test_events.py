"""
Tests for event creation, filtering, and retrieval.
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_event_lifecycle(client: AsyncClient) -> None:
    # 1. Register organizer account
    org_payload = {
        "email": "organizer@test.com",
        "password": "OrganizerPass123!",
        "full_name": "Test Organizer",
        "role": "organizer",
    }
    await client.post("/api/v1/auth/register", json=org_payload)

    # Login organizer
    login_res = await client.post(
        "/api/v1/auth/login",
        json={"email": "organizer@test.com", "password": "OrganizerPass123!"},
    )
    token = login_res.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Event
    now = datetime.now(timezone.utc)

    event_payload = {
        "title": "Clean Beach Drive 2026",
        "description": "Annual beach cleanup initiative organized by Voluntra.",
        "category": "Environment",
        "location_name": "Juhu Beach, Mumbai",
        "start_time": (now + timedelta(days=7)).isoformat(),
        "end_time": (now + timedelta(days=7, hours=4)).isoformat(),
        "application_deadline": (now + timedelta(days=5)).isoformat(),
        "roles": [
            {
                "role_title": "Beach Cleanup Crew",
                "description": "Collect and segregate recyclable waste.",
                "required_skills": ["Teamwork", "Physical Fitness"],
                "slots_total": 20,
            }
        ],
    }

    create_res = await client.post("/api/v1/events/", json=event_payload, headers=headers)
    assert create_res.status_code == 201
    event_data = create_res.json()["data"]
    assert event_data["title"] == "Clean Beach Drive 2026"
    assert len(event_data["roles"]) == 1

    event_id = event_data["id"]

    # 3. List events
    list_res = await client.get("/api/v1/events/?category=Environment")
    assert list_res.status_code == 200
    assert len(list_res.json()["data"]) >= 1

    # 4. Get single event by ID
    get_res = await client.get(f"/api/v1/events/{event_id}")
    assert get_res.status_code == 200
    assert get_res.json()["data"]["id"] == event_id

    # 5. Delete event
    del_res = await client.delete(f"/api/v1/events/{event_id}", headers=headers)
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True

    # 6. Verify event is deleted
    get_del_res = await client.get(f"/api/v1/events/{event_id}")
    assert get_del_res.status_code == 404

