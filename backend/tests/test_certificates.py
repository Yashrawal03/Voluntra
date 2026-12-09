"""
Tests for issuing, retrieving, and verifying volunteer certificates.
"""

from datetime import datetime, timedelta, timezone

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_certificate_lifecycle(client: AsyncClient) -> None:
    # 1. Setup Organizer & Event
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "cert_org@test.com",
            "password": "Password123!",
            "full_name": "Cert Org",
            "role": "organizer",
        },
    )
    org_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "cert_org@test.com", "password": "Password123!"},
    )
    org_token = org_login.json()["data"]["access_token"]
    org_headers = {"Authorization": f"Bearer {org_token}"}

    now = datetime.now(timezone.utc)

    event_res = await client.post(
        "/api/v1/events/",
        headers=org_headers,
        json={
            "title": "Tech Literacy Workshop",
            "description": "Teaching basic computer skills to senior citizens.",
            "category": "Education",
            "location_name": "Community Center, Delhi",
            "start_time": (now + timedelta(days=5)).isoformat(),
            "end_time": (now + timedelta(days=5, hours=3)).isoformat(),
            "application_deadline": (now + timedelta(days=3)).isoformat(),
            "roles": [{"role_title": "Instructor", "slots_total": 2}],
        },
    )
    event_data = event_res.json()["data"]
    event_id = event_data["id"]
    role_id = event_data["roles"][0]["id"]

    # 2. Setup Volunteer & Application
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "cert_vol@test.com",
            "password": "Password123!",
            "full_name": "Cert Volunteer",
            "role": "volunteer",
        },
    )
    vol_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "cert_vol@test.com", "password": "Password123!"},
    )
    vol_token = vol_login.json()["data"]["access_token"]
    vol_headers = {"Authorization": f"Bearer {vol_token}"}

    app_res = await client.post(
        "/api/v1/applications/",
        headers=vol_headers,
        json={
            "event_id": event_id,
            "role_id": role_id,
            "motivation_statement": "Happy to teach basic computer literacy skills.",
        },
    )
    app_id = app_res.json()["data"]["id"]

    # Accept application
    await client.patch(
        f"/api/v1/applications/{app_id}/status",
        headers=org_headers,
        json={"status": "accepted"},
    )

    # 3. Issue Certificate
    issue_res = await client.post(
        f"/api/v1/certificates/issue/{app_id}",
        headers=org_headers,
        json={"application_id": app_id, "title": "Certificate of Excellence in Volunteering"},
    )
    assert issue_res.status_code == 201
    cert_data = issue_res.json()["data"]
    cert_number = cert_data["certificate_number"]

    # 4. Volunteer retrieves certificates
    my_certs = await client.get("/api/v1/certificates/my", headers=vol_headers)
    assert my_certs.status_code == 200
    assert len(my_certs.json()["data"]) == 1

    # 5. Public verification endpoint
    verify_res = await client.get(f"/api/v1/certificates/{cert_number}")
    assert verify_res.status_code == 200
    assert verify_res.json()["data"]["certificate_number"] == cert_number
