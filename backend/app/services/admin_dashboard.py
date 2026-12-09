"""
Admin Dashboard Analytics Service — Phase 9.6.

Contains optimized queries for overview stats, monthly growth analytics,
activity feeds, top organizers, and top events.
Routes remain thin and delegate to this service.
"""

import calendar
from datetime import datetime, timezone
from typing import Any

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.certificate import Certificate
from app.models.event import Event
from app.models.notification import Notification
from app.models.user import User

logger = structlog.get_logger(__name__)

# ── Audit action constant ──────────────────────────────────────────────────────
ACTION_DASHBOARD_VIEWED = "dashboard_viewed"


class AdminDashboardService:
    """Static async methods for admin dashboard analytics operations."""

    @staticmethod
    async def _log_action(
        db: AsyncSession,
        admin_id: str,
        action: str,
        detail: dict[str, Any] | None = None,
    ) -> None:
        """Append an audit log entry for admin dashboard operations."""
        log = AuditLog(
            admin_id=admin_id,
            action=action,
            detail=detail,
        )
        db.add(log)
        await db.flush()
        logger.info("admin_dashboard_audit", admin_id=admin_id, action=action, detail=detail)

    # ── 1. Overview stats ──────────────────────────────────────────────────────

    @staticmethod
    async def get_overview_stats(
        db: AsyncSession,
        admin_id: str,
    ) -> dict[str, Any]:
        """Compute live platform aggregate statistics with TTL caching and concurrent query execution."""
        import asyncio
        from app.core.cache import cache

        cache_key = "admin:overview_stats"
        cached_data = await cache.get(cache_key)
        if cached_data is not None:
            await AdminDashboardService._log_action(db, admin_id, ACTION_DASHBOARD_VIEWED)
            return cached_data

        now = datetime.now(timezone.utc)

        # ── Execute queries concurrently via asyncio.gather ───────────────────
        q_users = db.execute(select(func.count()).select_from(User))
        q_roles = db.execute(select(User.role, func.count().label("cnt")).group_by(User.role))
        q_events = db.execute(select(func.count()).where(Event.deleted_at.is_(None)))
        q_upcoming = db.execute(
            select(func.count()).where(
                Event.deleted_at.is_(None),
                Event.start_time > now,
                Event.status != "cancelled",
            )
        )
        q_ongoing = db.execute(
            select(func.count()).where(
                Event.deleted_at.is_(None),
                Event.start_time <= now,
                Event.end_time >= now,
                Event.status != "cancelled",
            )
        )
        q_completed = db.execute(
            select(func.count()).where(
                Event.deleted_at.is_(None),
                (Event.end_time < now) | Event.status.in_(["completed", "archived"]),
            )
        )
        q_cancelled = db.execute(
            select(func.count()).where(Event.deleted_at.is_(None), Event.status == "cancelled")
        )
        q_event_status = db.execute(select(Event.status, func.count().label("cnt")).group_by(Event.status))
        q_apps = db.execute(select(func.count()).select_from(Application))
        q_app_status = db.execute(select(Application.status, func.count().label("cnt")).group_by(Application.status))
        q_certs = db.execute(select(func.count()).select_from(Certificate))
        q_notifs = db.execute(select(func.count()).select_from(Notification))

        (
            res_users,
            res_roles,
            res_events,
            res_upcoming,
            res_ongoing,
            res_completed,
            res_cancelled,
            res_event_status,
            res_apps,
            res_app_status,
            res_certs,
            res_notifs,
        ) = await asyncio.gather(
            q_users,
            q_roles,
            q_events,
            q_upcoming,
            q_ongoing,
            q_completed,
            q_cancelled,
            q_event_status,
            q_apps,
            q_app_status,
            q_certs,
            q_notifs,
        )

        total_users = res_users.scalar_one()
        role_counts: dict[str, int] = {row.role: row.cnt for row in res_roles}
        total_events = res_events.scalar_one()
        upcoming_events = res_upcoming.scalar_one()
        ongoing_events = res_ongoing.scalar_one()
        completed_events = res_completed.scalar_one()
        cancelled_events = res_cancelled.scalar_one()

        event_status_counts: dict[str, int] = {row.status: row.cnt for row in res_event_status}
        published_events = event_status_counts.get("published", 0)
        draft_events = event_status_counts.get("draft", 0)
        active_events = sum(v for k, v in event_status_counts.items() if k != "draft")

        total_apps = res_apps.scalar_one()
        app_status_counts: dict[str, int] = {row.status: row.cnt for row in res_app_status}
        accepted_apps = app_status_counts.get("accepted", 0)
        rejected_apps = app_status_counts.get("rejected", 0)
        pending_apps = app_status_counts.get("pending", 0)

        certs_issued = res_certs.scalar_one()
        notifs_sent = res_notifs.scalar_one()

        stats = {
            "total_users": total_users,
            "total_volunteers": role_counts.get("volunteer", 0),
            "total_organizers": role_counts.get("organizer", 0),
            "total_admins": role_counts.get("admin", 0),
            "total_events": total_events,
            "upcoming_events": upcoming_events,
            "ongoing_events": ongoing_events,
            "completed_events": completed_events,
            "cancelled_events": cancelled_events,
            "active_events": active_events,
            "published_events": published_events,
            "draft_events": draft_events,
            "total_applications": total_apps,
            "pending": pending_apps,
            "accepted": accepted_apps,
            "rejected": rejected_apps,
            "applications": total_apps,
            "accepted_applications": accepted_apps,
            "rejected_applications": rejected_apps,
            "pending_applications": pending_apps,
            "total_certificates_issued": certs_issued,
            "certificates_issued": certs_issued,
            "total_notifications_sent": notifs_sent,
            "notifications_sent": notifs_sent,
        }

        await cache.set(cache_key, stats, ttl_seconds=10.0)
        await AdminDashboardService._log_action(db, admin_id, ACTION_DASHBOARD_VIEWED)

        return stats

    # ── 2. Growth analytics ───────────────────────────────────────────────────

    @staticmethod
    async def get_growth_analytics(
        db: AsyncSession,
        year: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return 12-month growth analytics for a specified year (default current year)."""
        target_year = year or datetime.now(timezone.utc).year
        results: list[dict[str, Any]] = []

        for month in range(1, 13):
            # Compute boundary datetimes for month
            start_date = datetime(target_year, month, 1, 0, 0, 0, tzinfo=timezone.utc)
            last_day = calendar.monthrange(target_year, month)[1]
            end_date = datetime(target_year, month, last_day, 23, 59, 59, 999999, tzinfo=timezone.utc)

            new_users = (
                await db.execute(
                    select(func.count()).where(
                        User.created_at >= start_date, User.created_at <= end_date
                    )
                )
            ).scalar_one()

            new_volunteers = (
                await db.execute(
                    select(func.count()).where(
                        User.role == "volunteer",
                        User.created_at >= start_date,
                        User.created_at <= end_date,
                    )
                )
            ).scalar_one()

            new_organizers = (
                await db.execute(
                    select(func.count()).where(
                        User.role == "organizer",
                        User.created_at >= start_date,
                        User.created_at <= end_date,
                    )
                )
            ).scalar_one()

            new_events = (
                await db.execute(
                    select(func.count()).where(
                        Event.created_at >= start_date, Event.created_at <= end_date
                    )
                )
            ).scalar_one()

            new_applications = (
                await db.execute(
                    select(func.count()).where(
                        Application.created_at >= start_date, Application.created_at <= end_date
                    )
                )
            ).scalar_one()

            new_certificates = (
                await db.execute(
                    select(func.count()).where(
                        Certificate.issued_at >= start_date, Certificate.issued_at <= end_date
                    )
                )
            ).scalar_one()

            results.append({
                "month": month,
                "month_name": calendar.month_abbr[month],
                "year": target_year,
                "new_users": new_users,
                "new_volunteers": new_volunteers,
                "new_organizers": new_organizers,
                "new_events": new_events,
                "new_applications": new_applications,
                "new_certificates": new_certificates,
            })

        return results

    # ── 3. Activity feed ───────────────────────────────────────────────────────

    @staticmethod
    async def get_activity_feed(
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict[str, Any]], int]:
        """Return recent activity feed from audit logs (newest first)."""
        stmt = select(AuditLog).order_by(AuditLog.created_at.desc())

        # Count total
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await db.execute(count_stmt)
        total: int = total_result.scalar_one()

        # Paginate
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        logs = list(result.scalars().all())

        rows = [
            {
                "id": log.id,
                "admin_id": log.admin_id,
                "target_user_id": log.target_user_id,
                "target_event_id": log.target_event_id,
                "action": log.action,
                "detail": log.detail,
                "created_at": log.created_at,
            }
            for log in logs
        ]

        return rows, total

    # ── 4. Top organizers ─────────────────────────────────────────────────────

    @staticmethod
    async def get_top_organizers(
        db: AsyncSession,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """Return top organizers ranked by events created and volunteers served."""
        stmt = select(User).where(User.role == "organizer", User.deleted_at.is_(None))
        result = await db.execute(stmt)
        organizers = list(result.scalars().all())

        items: list[dict[str, Any]] = []
        for org in organizers:
            # Events created
            events_count = (
                await db.execute(select(func.count()).where(Event.organizer_id == org.id))
            ).scalar_one()

            # Volunteers served (accepted apps for org's events)
            volunteers_served = (
                await db.execute(
                    select(func.count())
                    .select_from(Application)
                    .join(Event, Application.event_id == Event.id)
                    .where(Event.organizer_id == org.id, Application.status == "accepted")
                )
            ).scalar_one()

            # Total applications received across org's events
            applications_received = (
                await db.execute(
                    select(func.count())
                    .select_from(Application)
                    .join(Event, Application.event_id == Event.id)
                    .where(Event.organizer_id == org.id)
                )
            ).scalar_one()

            items.append({
                "organizer_id": org.id,
                "organizer_name": org.full_name,
                "organizer_email": org.email,
                "events_created": events_count,
                "volunteers_served": volunteers_served,
                "applications_received": applications_received,
            })

        # Sort by volunteers_served desc, events_created desc, applications_received desc
        items.sort(
            key=lambda x: (x["volunteers_served"], x["events_created"], x["applications_received"]),
            reverse=True,
        )

        return items[:limit]

    # ── 5. Top events ─────────────────────────────────────────────────────────

    @staticmethod
    async def get_top_events(
        db: AsyncSession,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """Return most popular events ranked by applications and accepted volunteers."""
        stmt = select(Event).options(selectinload(Event.organizer)).where(Event.deleted_at.is_(None))
        result = await db.execute(stmt)
        events = list(result.scalars().all())

        items: list[dict[str, Any]] = []
        for ev in events:
            apps_count = (
                await db.execute(select(func.count()).where(Application.event_id == ev.id))
            ).scalar_one()

            accepted_volunteers = (
                await db.execute(
                    select(func.count()).where(
                        Application.event_id == ev.id, Application.status == "accepted"
                    )
                )
            ).scalar_one()

            items.append({
                "event_id": ev.id,
                "title": ev.title,
                "category": ev.category,
                "status": ev.status,
                "organizer_name": ev.organizer.full_name if ev.organizer else None,
                "applications_count": apps_count,
                "accepted_volunteers_count": accepted_volunteers,
            })

        # Sort by applications_count desc, accepted_volunteers_count desc
        items.sort(
            key=lambda x: (x["applications_count"], x["accepted_volunteers_count"]),
            reverse=True,
        )

        return items[:limit]
