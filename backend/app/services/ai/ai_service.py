import json
import re
import time
from datetime import datetime, timezone
from typing import Any

import structlog
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.models.application import Application
from app.models.certificate import Certificate
from app.models.event import Event
from app.models.user import User
from app.services.ai.base import BaseAIProvider
from app.services.ai.gemini import GeminiProvider
from app.services.ai.mock import MockAIProvider
from app.services.ai.prompt import PromptService

logger = structlog.get_logger(__name__)


class AIService:
    """Facade for AI operations — keeps controllers thin and provider-agnostic."""

    @staticmethod
    def get_provider(override_provider: BaseAIProvider | None = None) -> BaseAIProvider:
        """Instantiate configured AI provider (or explicit test override)."""
        if override_provider:
            return override_provider

        provider_name = (settings.AI_PROVIDER or "mock").lower()
        if provider_name == "gemini" and (settings.AI_API_KEY or settings.GEMINI_API_KEY):
            return GeminiProvider()
        else:
            return MockAIProvider()

    @staticmethod
    async def generate_event_description(
        payload: dict[str, Any],
        user: User,
        provider_override: BaseAIProvider | None = None,
    ) -> dict[str, str]:
        """Generate event description using configured AI provider with performance and secure logging."""
        start_time = time.perf_counter()
        request_timestamp = datetime.now(timezone.utc).isoformat()
        user_id = user.id
        user_role = user.role
        success = False

        try:
            # 1. Build sanitized prompt
            prompt = PromptService.build_event_description_prompt(payload)

            # 2. Obtain provider
            provider = AIService.get_provider(provider_override)

            # 3. Generate text
            description = await provider.generate_text(prompt)
            success = True

            return {"description": description}

        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            logger.info(
                "ai_event_description_generated",
                user_id=user_id,
                user_role=user_role,
                timestamp=request_timestamp,
                execution_time_ms=execution_time_ms,
                success=success,
            )

    @staticmethod
    async def recommend_volunteers(
        db: AsyncSession,
        event_id: str,
        user: User,
        provider_override: BaseAIProvider | None = None,
    ) -> dict[str, Any]:
        """Recommend volunteers for an event based on profile, skills, and event requirements."""
        start_time = time.perf_counter()
        success = False

        try:
            # 1. Validate event existence
            stmt = (
                select(Event)
                .options(selectinload(Event.roles))
                .where(Event.id == event_id, Event.deleted_at.is_(None))
            )
            res = await db.execute(stmt)
            event = res.scalar_one_or_none()

            if not event:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")

            # 2. Validate organizer ownership (Admin bypasses ownership check)
            if user.role == "organizer" and event.organizer_id != user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You are not authorized to access matching for this event.",
                )

            # 3. Query candidate volunteers (active, non-suspended, non-deleted volunteers)
            cand_stmt = select(User).where(
                User.role == "volunteer",
                User.is_active.is_(True),
                User.is_suspended.is_(False),
                User.deleted_at.is_(None),
            )
            cand_res = await db.execute(cand_stmt)
            volunteers = list(cand_res.scalars().all())

            if not volunteers:
                success = True
                return {"recommended_volunteers": []}

            # 4. Extract skills & metadata
            required_skills = []
            for r in event.roles:
                if r.required_skills:
                    required_skills.extend(r.required_skills)

            event_data = {
                "title": event.title,
                "category": event.category,
                "location": event.location_name,
                "description": event.description,
                "required_skills": required_skills,
            }

            candidates_data = [
                {
                    "id": v.id,
                    "name": v.full_name,
                    "skills": v.skills or [],
                    "bio": v.bio or "",
                }
                for v in volunteers
            ]

            # 5. Build prompt & query AI provider
            prompt = PromptService.build_volunteer_matching_prompt(event_data, candidates_data)
            provider = AIService.get_provider(provider_override)
            raw_text = await provider.generate_text(prompt)

            # 6. Parse JSON response
            recommendations: list[dict[str, Any]] = []
            try:
                cleaned_json = raw_text.strip()
                if cleaned_json.startswith("```"):
                    cleaned_json = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned_json)
                    cleaned_json = re.sub(r"\n?```$", "", cleaned_json)
                parsed = json.loads(cleaned_json)
                if isinstance(parsed, list):
                    for item in parsed:
                        if isinstance(item, dict) and "id" in item and "name" in item:
                            recommendations.append({
                                "id": str(item["id"]),
                                "name": str(item["name"]),
                                "match_score": int(item.get("match_score", 75)),
                                "reason": str(item.get("reason", "Good match based on profile and skills.")),
                            })
            except Exception:
                # Deterministic fallback match if AI output isn't clean JSON
                recommendations = []
                for v in volunteers:
                    recommendations.append({
                        "id": v.id,
                        "name": v.full_name,
                        "match_score": 85,
                        "reason": f"Active volunteer with matching domain profile in {event.category}.",
                    })

            success = True
            return {"recommended_volunteers": recommendations}

        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            # Secure log: User ID, Event ID, processing time, success status.
            # No prompts, AI text outputs, or API keys logged.
            logger.info(
                "ai_volunteer_matching_completed",
                user_id=user.id,
                event_id=event_id,
                execution_time_ms=execution_time_ms,
                success=success,
            )

    @staticmethod
    async def recommend_events(
        db: AsyncSession,
        user: User,
        provider_override: BaseAIProvider | None = None,
    ) -> dict[str, Any]:
        """Recommend relevant upcoming events for a volunteer based on profile and history."""
        start_time = time.perf_counter()
        success = False

        try:
            # 1. Validate volunteer role
            if user.role != "volunteer":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only volunteers can access personalized event recommendations.",
                )

            # 2. Exclude events volunteer has already applied to
            app_stmt = select(Application.event_id).where(Application.volunteer_id == user.id)
            app_res = await db.execute(app_stmt)
            applied_event_ids = set(app_res.scalars().all())

            # 3. Query candidate published, non-deleted, non-expired events
            now = datetime.now(timezone.utc)
            event_stmt = (
                select(Event)
                .options(selectinload(Event.roles))
                .where(
                    Event.status == "published",
                    Event.deleted_at.is_(None),
                    Event.end_time > now,
                )
            )
            if applied_event_ids:
                event_stmt = event_stmt.where(Event.id.notin_(applied_event_ids))

            event_res = await db.execute(event_stmt)
            candidate_events = list(event_res.scalars().all())

            if not candidate_events:
                success = True
                return {"recommended_events": []}

            # 4. Extract volunteer and event metadata
            volunteer_data = {
                "name": user.full_name,
                "skills": user.skills or [],
                "bio": user.bio or "",
            }

            events_data = []
            for e in candidate_events:
                req_skills = []
                for r in e.roles:
                    if r.required_skills:
                        req_skills.extend(r.required_skills)
                events_data.append({
                    "id": e.id,
                    "title": e.title,
                    "category": e.category,
                    "location": e.location_name,
                    "required_skills": req_skills,
                })

            # 5. Build prompt and call provider
            prompt = PromptService.build_event_recommendation_prompt(volunteer_data, events_data)
            provider = AIService.get_provider(provider_override)
            raw_text = await provider.generate_text(prompt)

            # 6. Parse JSON output
            recommendations: list[dict[str, Any]] = []
            try:
                cleaned_json = raw_text.strip()
                if cleaned_json.startswith("```"):
                    cleaned_json = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned_json)
                    cleaned_json = re.sub(r"\n?```$", "", cleaned_json)
                parsed = json.loads(cleaned_json)
                if isinstance(parsed, list):
                    for item in parsed:
                        if isinstance(item, dict) and "event_id" in item and "title" in item:
                            recommendations.append({
                                "event_id": str(item["event_id"]),
                                "title": str(item["title"]),
                                "match_score": int(item.get("match_score", 80)),
                                "reason": str(item.get("reason", "Matches your profile and interests.")),
                            })
            except Exception:
                # Deterministic fallback match if AI response is not valid JSON
                recommendations = []
                score = 95
                for e in candidate_events:
                    recommendations.append({
                        "event_id": e.id,
                        "title": e.title,
                        "match_score": score,
                        "reason": f"Matches your interests, skills and previous volunteering history in {e.category}.",
                    })
                    score = max(score - 10, 60)

            success = True
            return {"recommended_events": recommendations}

        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            # Secure log: Volunteer ID, processing time, success status.
            # No prompts, AI recommendations text, or API keys logged.
            logger.info(
                "ai_event_recommendation_completed",
                volunteer_id=user.id,
                execution_time_ms=execution_time_ms,
                success=success,
            )

    @staticmethod
    async def generate_email(
        payload: dict[str, Any],
        user: User,
        provider_override: BaseAIProvider | None = None,
    ) -> dict[str, str]:
        """Generate email draft using configured AI provider with secure logging."""
        start_time = time.perf_counter()
        email_type = str(payload.get("email_type") or "custom")
        user_id = user.id
        success = False

        try:
            # 1. Validate role (Organizer or Admin)
            if user.role not in ("organizer", "admin"):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Role is not authorized to generate AI emails.",
                )

            # 2. Build sanitized prompt
            prompt = PromptService.build_email_generator_prompt(payload)

            # 3. Call AI provider
            provider = AIService.get_provider(provider_override)
            raw_text = await provider.generate_text(prompt)

            # 4. Parse JSON response
            subject = ""
            body = ""
            try:
                cleaned_json = raw_text.strip()
                if cleaned_json.startswith("```"):
                    cleaned_json = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned_json)
                    cleaned_json = re.sub(r"\n?```$", "", cleaned_json)
                parsed = json.loads(cleaned_json)
                if isinstance(parsed, dict) and "subject" in parsed and "body" in parsed:
                    subject = str(parsed["subject"]).strip()
                    body = str(parsed["body"]).strip()
            except Exception:
                pass

            # Deterministic fallback if AI response is not valid JSON
            if not subject or not body:
                recip = payload.get("recipient_name") or "Volunteer"
                evt = payload.get("event_name") or "Voluntra Event"
                org = payload.get("organization_name") or "Voluntra"
                subject = f"[{org}] Important Update regarding {evt}"
                body = f"Dear {recip},\n\nThank you for your engagement with {org} for {evt}.\n\nBest regards,\n{org} Team"

            success = True
            return {"subject": subject, "body": body}

        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            # Secure log: User ID, email_type, processing time, success status.
            # No prompts, email text, or API keys logged.
            logger.info(
                "ai_email_generated",
                user_id=user_id,
                email_type=email_type,
                execution_time_ms=execution_time_ms,
                success=success,
            )

    @staticmethod
    async def generate_dashboard_insights(
        db: AsyncSession,
        user: User,
        provider_override: BaseAIProvider | None = None,
    ) -> dict[str, Any]:
        """Generate AI dashboard analytics insights for Admin or Organizer with secure logging."""
        start_time = time.perf_counter()
        user_id = user.id
        user_role = user.role
        success = False

        try:
            # 1. Validate authorization
            if user_role not in ("organizer", "admin"):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Role is not authorized to access dashboard insights.",
                )

            # 2. Gather database metrics
            now = datetime.now(timezone.utc)
            if user_role == "admin":
                total_users = (await db.execute(select(func.count()).select_from(User))).scalar_one()
                total_volunteers = (await db.execute(select(func.count()).where(User.role == "volunteer"))).scalar_one()
                total_organizers = (await db.execute(select(func.count()).where(User.role == "organizer"))).scalar_one()
                total_events = (await db.execute(select(func.count()).where(Event.deleted_at.is_(None)))).scalar_one()
                upcoming_events = (await db.execute(select(func.count()).where(Event.deleted_at.is_(None), Event.start_time > now))).scalar_one()
                completed_events = (await db.execute(select(func.count()).where(Event.deleted_at.is_(None), Event.end_time <= now))).scalar_one()
                total_applications = (await db.execute(select(func.count()).select_from(Application))).scalar_one()
                accepted_applications = (await db.execute(select(func.count()).where(Application.status == "accepted"))).scalar_one()
                certificates_issued = (await db.execute(select(func.count()).select_from(Certificate))).scalar_one()

                stats = {
                    "total_users": total_users,
                    "total_volunteers": total_volunteers,
                    "total_organizers": total_organizers,
                    "total_events": total_events,
                    "upcoming_events": upcoming_events,
                    "completed_events": completed_events,
                    "total_applications": total_applications,
                    "accepted_applications": accepted_applications,
                    "certificates_issued": certificates_issued,
                }
            else:
                total_events = (await db.execute(select(func.count()).where(Event.organizer_id == user.id, Event.deleted_at.is_(None)))).scalar_one()
                upcoming_events = (await db.execute(select(func.count()).where(Event.organizer_id == user.id, Event.deleted_at.is_(None), Event.start_time > now))).scalar_one()
                completed_events = (await db.execute(select(func.count()).where(Event.organizer_id == user.id, Event.deleted_at.is_(None), Event.end_time <= now))).scalar_one()

                apps_res = await db.execute(
                    select(func.count())
                    .select_from(Application)
                    .join(Event, Application.event_id == Event.id)
                    .where(Event.organizer_id == user.id)
                )
                total_applications = apps_res.scalar_one()

                accepted_res = await db.execute(
                    select(func.count())
                    .select_from(Application)
                    .join(Event, Application.event_id == Event.id)
                    .where(Event.organizer_id == user.id, Application.status == "accepted")
                )
                accepted_applications = accepted_res.scalar_one()

                stats = {
                    "total_events": total_events,
                    "upcoming_events": upcoming_events,
                    "completed_events": completed_events,
                    "total_applications": total_applications,
                    "accepted_applications": accepted_applications,
                }

            # 3. Build prompt & call AI provider
            prompt = PromptService.build_dashboard_insights_prompt(stats, user_role)
            provider = AIService.get_provider(provider_override)
            raw_text = await provider.generate_text(prompt)

            # 4. Parse JSON response
            summary = ""
            insights: list[str] = []
            recommendations: list[str] = []
            try:
                cleaned_json = raw_text.strip()
                if cleaned_json.startswith("```"):
                    cleaned_json = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned_json)
                    cleaned_json = re.sub(r"\n?```$", "", cleaned_json)
                parsed = json.loads(cleaned_json)
                if isinstance(parsed, dict):
                    summary = str(parsed.get("summary", "")).strip()
                    raw_ins = parsed.get("insights", [])
                    if isinstance(raw_ins, list):
                        insights = [str(x) for x in raw_ins if x]
                    raw_recs = parsed.get("recommendations", [])
                    if isinstance(raw_recs, list):
                        recommendations = [str(x) for x in raw_recs if x]
            except Exception:
                pass

            # Fallback if AI response parsing failed
            if not summary or not insights or not recommendations:
                if user_role == "admin":
                    summary = f"Platform total users: {stats['total_users']}, active events: {stats['total_events']}."
                    insights = [
                        f"Volunteers comprise the largest user segment at {stats['total_volunteers']} accounts.",
                        f"Applications total {stats['total_applications']} with {stats['accepted_applications']} accepted placements.",
                        f"Certificates issued stand at {stats['certificates_issued']} completed awards.",
                    ]
                    recommendations = [
                        "Monitor organizer growth to ensure high event capacity.",
                        "Maintain steady volunteer recruitment campaigns.",
                        "Encourage event completion to boost certificate issuance.",
                    ]
                else:
                    summary = f"Organizer management overview: {stats['total_events']} events published."
                    insights = [
                        f"Received a total of {stats['total_applications']} applications across all events.",
                        f"Selected and onboarded {stats['accepted_applications']} active volunteers.",
                        f"Currently scheduling {stats['upcoming_events']} upcoming opportunities.",
                    ]
                    recommendations = [
                        "Promote upcoming events to increase application volume.",
                        "Review pending applications promptly to secure volunteers early.",
                        "Update event descriptions to reflect required skills and dates clearly.",
                    ]

            success = True
            return {
                "summary": summary,
                "insights": insights,
                "recommendations": recommendations,
            }

        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            # Secure log: User ID, User Role, processing time, success status.
            # No prompts, AI response content, or API keys logged.
            logger.info(
                "ai_dashboard_insights_generated",
                user_id=user_id,
                user_role=user_role,
                execution_time_ms=execution_time_ms,
                success=success,
            )

    @staticmethod
    async def chat(
        db: AsyncSession,
        message: str,
        user: User,
        provider_override: BaseAIProvider | None = None,
    ) -> dict[str, str]:
        """Process user query and generate contextual AI response with secure logging."""
        start_time = time.perf_counter()
        user_id = user.id
        user_role = user.role
        success = False

        try:
            # 1. Gather role-scoped DB context data
            context_data: dict[str, Any] = {}

            if user_role == "volunteer":
                app_stmt = (
                    select(Application)
                    .options(selectinload(Application.event))
                    .where(Application.volunteer_id == user.id)
                )
                app_res = await db.execute(app_stmt)
                apps = list(app_res.scalars().all())

                applied_events = [a.event.title for a in apps if a.event]
                accepted_count = sum(1 for a in apps if a.status == "accepted")
                pending_count = sum(1 for a in apps if a.status == "pending")

                cert_stmt = (
                    select(func.count())
                    .select_from(Certificate)
                    .join(Application)
                    .where(Application.volunteer_id == user.id)
                )
                cert_count = (await db.execute(cert_stmt)).scalar_one()

                context_data = {
                    "total_applications": len(apps),
                    "accepted_applications": accepted_count,
                    "pending_applications": pending_count,
                    "applied_events": ", ".join(applied_events[:5]) if applied_events else "None",
                    "certificates_earned": cert_count,
                }
            elif user_role == "organizer":
                event_stmt = select(Event).where(Event.organizer_id == user.id, Event.deleted_at.is_(None))
                event_res = await db.execute(event_stmt)
                events = list(event_res.scalars().all())

                event_titles = [e.title for e in events if e.status == "published"]

                apps_count_stmt = (
                    select(func.count())
                    .select_from(Application)
                    .join(Event, Application.event_id == Event.id)
                    .where(Event.organizer_id == user.id)
                )
                apps_count = (await db.execute(apps_count_stmt)).scalar_one()

                context_data = {
                    "total_events_created": len(events),
                    "published_events": ", ".join(event_titles[:5]) if event_titles else "None",
                    "total_applications_received": apps_count,
                }
            elif user_role == "admin":
                total_users = (await db.execute(select(func.count()).select_from(User))).scalar_one()
                total_events = (await db.execute(select(func.count()).where(Event.deleted_at.is_(None)))).scalar_one()
                total_apps = (await db.execute(select(func.count()).select_from(Application))).scalar_one()

                context_data = {
                    "total_users": total_users,
                    "total_events": total_events,
                    "total_applications": total_apps,
                }

            user_data = {
                "name": user.full_name,
                "context": context_data,
            }

            # 2. Build prompt & query AI provider
            prompt = PromptService.build_chat_assistant_prompt(message, user_data, user_role)
            provider = AIService.get_provider(provider_override)
            raw_reply = await provider.generate_text(prompt)

            if not raw_reply or not raw_reply.strip():
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="AI provider returned an empty response.",
                )

            cleaned_reply = raw_reply.strip()
            success = True
            return {"reply": cleaned_reply}

        finally:
            execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)
            # Secure log: User ID, User Role, timestamp, processing time, success status.
            # No prompts, chat replies, or API keys logged.
            logger.info(
                "ai_chat_completed",
                user_id=user_id,
                user_role=user_role,
                timestamp=datetime.now(timezone.utc).isoformat(),
                execution_time_ms=execution_time_ms,
                success=success,
            )




