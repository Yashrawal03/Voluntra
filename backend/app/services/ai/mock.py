"""
Mock AI Provider — Phase 10.1.

Simulates AI text generation for local testing, fallback, and automated unit tests.
Supports configurable mock error responses for testing edge cases (timeout, empty response, failure).
"""

import asyncio
from typing import Literal

from fastapi import HTTPException, status

from app.services.ai.base import BaseAIProvider


class MockAIProvider(BaseAIProvider):
    """Mock AI Provider for testing and fallback environments."""

    def __init__(
        self,
        mode: Literal["success", "timeout", "empty", "failure"] = "success",
        delay: float = 0.0,
    ) -> None:
        self.mode = mode
        self.delay = delay

    async def generate_text(self, prompt: str) -> str:
        """Simulate AI text generation or failure modes."""
        if self.delay > 0:
            await asyncio.sleep(self.delay)

        if self.mode == "timeout":
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="AI provider request timed out. Please try again.",
            )
        elif self.mode == "empty":
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="AI provider returned an empty response.",
            )
        elif self.mode == "failure":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI provider network error or service unavailable.",
            )

        if "VOLUNTEER MATCHING" in prompt:
            # Parse candidate IDs from prompt if present
            import json
            import re
            candidate_matches = re.findall(r"ID:\s*([a-f0-9\-]+)\s*\|\s*Name:\s*([^|]+)", prompt)
            recommendations = []
            if candidate_matches:
                score = 96
                for c_id, c_name in candidate_matches:
                    recommendations.append({
                        "id": c_id.strip(),
                        "name": c_name.strip(),
                        "match_score": score,
                        "reason": "Strong skill alignment with event domain and active volunteering experience.",
                    })
                    score = max(score - 10, 60)
            else:
                recommendations = [
                    {
                        "id": "mock-vol-1",
                        "name": "Jane Volunteer",
                        "match_score": 95,
                        "reason": "Excellent skill match with prior volunteering experience.",
                    }
                ]
            return json.dumps(recommendations)

        if "EVENT RECOMMENDATION" in prompt:
            import json
            import re
            event_matches = re.findall(r"Event ID:\s*([a-f0-9\-]+)\s*\|\s*Title:\s*([^|]+)", prompt)
            recommendations = []
            if event_matches:
                score = 95
                for e_id, e_title in event_matches:
                    recommendations.append({
                        "event_id": e_id.strip(),
                        "title": e_title.strip(),
                        "match_score": score,
                        "reason": "Matches your interests, skills and previous volunteering history.",
                    })
                    score = max(score - 10, 60)
            else:
                recommendations = [
                    {
                        "event_id": "mock-event-1",
                        "title": "Tree Plantation Drive",
                        "match_score": 95,
                        "reason": "Matches your interests, skills and previous volunteering history.",
                    }
                ]
            return json.dumps(recommendations)

        if "EMAIL GENERATOR" in prompt:
            import json
            import re

            recip_match = re.search(r"Recipient Name:\s*([^\n]+)", prompt)
            event_match = re.search(r"Event Name:\s*([^\n]+)", prompt)
            org_match = re.search(r"Organization Name:\s*([^\n]+)", prompt)
            type_match = re.search(r"Email Type:\s*([^\n]+)", prompt)

            recip = recip_match.group(1).strip() if recip_match else "Volunteer"
            event_name = event_match.group(1).strip() if event_match else "Voluntra Event"
            org_name = org_match.group(1).strip() if org_match else "Voluntra"
            email_type = type_match.group(1).strip() if type_match else "custom"

            subject_title = email_type.replace("_", " ").title()
            subject = f"[{org_name}] Important Update: {subject_title} for {event_name}"
            body = (
                f"Dear {recip},\n\n"
                f"We are reaching out from {org_name} regarding the upcoming {event_name}. "
                f"Thank you for your ongoing commitment and support towards our community initiatives. "
                f"Please let us know if you have any questions or require further assistance.\n\n"
                f"Best regards,\n"
                f"{org_name} Team"
            )
            return json.dumps({"subject": subject, "body": body})

        if "DASHBOARD INSIGHTS" in prompt:
            import json

            if "System Admin" in prompt:
                summary = "Platform health remains strong with healthy volunteer signups and consistent event publishing across active categories."
                insights = [
                    "Volunteer registration growth has steadily outpaced organizer registrations.",
                    "Application acceptance rates indicate high candidate quality across primary event categories.",
                    "Certificate issuance metrics demonstrate strong event completion and volunteer retention.",
                ]
                recommendations = [
                    "Expand organizer onboarding initiatives to create more diverse volunteer opportunities.",
                    "Streamline application review workflows for high-demand event categories.",
                    "Implement automated reminder notifications to maximize volunteer attendance.",
                ]
            else:
                summary = "Organizer event activities show positive volunteer participation and steady application volume across scheduled events."
                insights = [
                    "Application response rates reflect strong community interest in your events.",
                    "Volunteer selection rates are optimal for meeting event slot requirements.",
                    "Event completion metrics demonstrate reliable volunteer turnouts.",
                ]
                recommendations = [
                    "Publish event schedules further in advance to increase early applications.",
                    "Leverage clear role descriptions and required skills to attract specialized volunteers.",
                    "Send timely event reminders and post-event thank you messages to foster volunteer loyalty.",
                ]

            return json.dumps({
                "summary": summary,
                "insights": insights,
                "recommendations": recommendations,
            })

        if "VOLUNTRA AI ASSISTANT" in prompt:
            import re
            msg_match = re.search(r'USER MESSAGE:\s*"([^"]+)"', prompt)
            msg = msg_match.group(1).strip().lower() if msg_match else ""

            if "event" in msg or "upcoming" in msg or "applied" in msg:
                return "Here is your event summary: You have active event opportunities listed on your Voluntra dashboard. Check the Events tab to apply or manage your schedule."
            elif "certificate" in msg:
                return "Certificates earned for completed volunteer events are available for download under your Certificates section."
            elif "stat" in msg or "analytic" in msg or "dashboard" in msg:
                return "Your dashboard provides live statistics on volunteering activity, applications, and engagement metrics."
            else:
                return "Hello! I am your Voluntra AI Assistant. How can I help you today with events, applications, or platform guidance?"

        # Generate realistic mock description from prompt
        return (
            "Join us for an impactful volunteer drive dedicated to community service and sustainability. "
            "Volunteers will collaborate closely on environmental initiatives, learning key skills while "
            "making a tangible difference in the community. Everyone is welcome to participate and contribute "
            "towards a cleaner, greener future. Bring your enthusiasm, teamwork, and passion for positive change. "
            "Together, we can achieve remarkable goals and support sustainable local development for generations to come."
        )
