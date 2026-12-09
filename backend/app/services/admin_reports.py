"""
Admin Reports & Export Service — Phase 9.7.

Generates CSV and Excel exports for Users, Events, Applications, and Certificates,
along with JSON summary reports and audit logging.
"""

import csv
import io
from datetime import datetime, timezone
from typing import Any, Literal

import openpyxl
import openpyxl.utils
import structlog
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.application import Application
from app.models.audit_log import AuditLog
from app.models.certificate import Certificate
from app.models.event import Event
from app.models.user import User

logger = structlog.get_logger(__name__)

# ── Audit Action Constants ────────────────────────────────────────────────────
ACTION_USERS_EXPORTED = "users_exported"
ACTION_EVENTS_EXPORTED = "events_exported"
ACTION_APPLICATIONS_EXPORTED = "applications_exported"
ACTION_CERTIFICATES_EXPORTED = "certificates_exported"
ACTION_REPORTS_SUMMARY = "reports_summary_viewed"

MEDIA_TYPE_CSV = "text/csv; charset=utf-8"
MEDIA_TYPE_EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class AdminReportsService:
    """Static async methods for admin reports and data exports."""

    @staticmethod
    async def _log_export_action(
        db: AsyncSession,
        admin_id: str,
        action: str,
        filters: dict[str, Any] | None = None,
    ) -> None:
        """Append an audit log record for export operations."""
        log = AuditLog(
            admin_id=admin_id,
            action=action,
            detail=filters,
        )
        db.add(log)
        await db.flush()
        logger.info("admin_report_export", admin_id=admin_id, action=action, filters=filters)

    @staticmethod
    def _validate_date_range(start_date: datetime | None, end_date: datetime | None) -> None:
        """Validate that start_date is not after end_date."""
        if start_date and end_date and start_date > end_date:
            raise HTTPException(
                status_code=422,
                detail="Invalid date range: start_date cannot be after end_date.",
            )

    @staticmethod
    def _build_csv(headers: list[str], rows: list[list[Any]]) -> bytes:
        """Generate UTF-8 encoded CSV byte buffer (with BOM for Excel compatibility)."""
        output = io.StringIO()
        output.write("\ufeff")  # UTF-8 BOM
        writer = csv.writer(output)
        writer.writerow(headers)
        for row in rows:
            writer.writerow([str(v) if v is not None else "" for v in row])
        return output.getvalue().encode("utf-8")

    @staticmethod
    def _build_excel(headers: list[str], rows: list[list[Any]], sheet_title: str = "Report") -> bytes:
        """Generate openpyxl Excel workbook byte buffer."""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = sheet_title
        ws.append(headers)

        for row in rows:
            ws.append([str(v) if v is not None else "" for v in row])

        # Auto-adjust column width
        for col in ws.columns:
            max_len = max((len(str(cell.value or "")) for cell in col), default=10)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    # ── 1. Export Users ────────────────────────────────────────────────────────

    @staticmethod
    async def export_users(
        db: AsyncSession,
        admin_id: str,
        *,
        export_format: Literal["csv", "excel"] = "csv",
        role: str | None = None,
        is_active: bool | None = None,
        is_verified: bool | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> tuple[bytes, str, str]:
        """Export filtered user records as CSV or Excel stream."""
        AdminReportsService._validate_date_range(start_date, end_date)

        stmt = select(User).where(User.deleted_at.is_(None))
        if role:
            stmt = stmt.where(User.role == role)
        if is_active is not None:
            stmt = stmt.where(User.is_active == is_active)
        if is_verified is not None:
            stmt = stmt.where(User.is_verified == is_verified)
        if start_date:
            stmt = stmt.where(User.created_at >= start_date)
        if end_date:
            stmt = stmt.where(User.created_at <= end_date)

        stmt = stmt.order_by(User.created_at.desc())
        result = await db.execute(stmt)
        users = list(result.scalars().all())

        headers = [
            "User ID", "Full Name", "Email", "Phone", "Role",
            "Is Active", "Is Verified", "Is Suspended", "Trust Score", "Created At",
        ]
        rows = [
            [
                u.id,
                u.full_name,
                u.email,
                u.phone,
                u.role,
                u.is_active,
                u.is_verified,
                u.is_suspended,
                u.trust_score,
                u.created_at.isoformat() if u.created_at else "",
            ]
            for u in users
        ]

        await AdminReportsService._log_export_action(
            db,
            admin_id,
            ACTION_USERS_EXPORTED,
            {
                "format": export_format,
                "role": role,
                "is_active": is_active,
                "is_verified": is_verified,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "count": len(users),
            },
        )

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        if export_format == "excel":
            content = AdminReportsService._build_excel(headers, rows, sheet_title="Users")
            filename = f"users_report_{timestamp}.xlsx"
            media_type = MEDIA_TYPE_EXCEL
        else:
            content = AdminReportsService._build_csv(headers, rows)
            filename = f"users_report_{timestamp}.csv"
            media_type = MEDIA_TYPE_CSV

        return content, filename, media_type

    # ── 2. Export Events ───────────────────────────────────────────────────────

    @staticmethod
    async def export_events(
        db: AsyncSession,
        admin_id: str,
        *,
        export_format: Literal["csv", "excel"] = "csv",
        status: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> tuple[bytes, str, str]:
        """Export filtered event records as CSV or Excel stream."""
        AdminReportsService._validate_date_range(start_date, end_date)

        stmt = select(Event).options(selectinload(Event.organizer)).where(Event.deleted_at.is_(None))
        if status:
            stmt = stmt.where(Event.status == status)
        if category:
            stmt = stmt.where(Event.category == category)
        if start_date:
            stmt = stmt.where(Event.created_at >= start_date)
        if end_date:
            stmt = stmt.where(Event.created_at <= end_date)

        stmt = stmt.order_by(Event.created_at.desc())
        result = await db.execute(stmt)
        events = list(result.scalars().all())

        rows: list[list[Any]] = []
        for ev in events:
            # Count applications & accepted volunteers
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

            rows.append([
                ev.id,
                ev.title,
                ev.category,
                ev.location_name,
                ev.status,
                ev.is_featured,
                ev.organizer_id,
                ev.organizer.full_name if ev.organizer else "",
                ev.organizer.email if ev.organizer else "",
                ev.start_time.isoformat() if ev.start_time else "",
                ev.end_time.isoformat() if ev.end_time else "",
                ev.application_deadline.isoformat() if ev.application_deadline else "",
                apps_count,
                accepted_volunteers,
                ev.created_at.isoformat() if ev.created_at else "",
            ])

        headers = [
            "Event ID", "Title", "Category", "Location", "Status",
            "Is Featured", "Organizer ID", "Organizer Name", "Organizer Email",
            "Start Time", "End Time", "Application Deadline",
            "Total Applications", "Accepted Volunteers", "Created At",
        ]

        await AdminReportsService._log_export_action(
            db,
            admin_id,
            ACTION_EVENTS_EXPORTED,
            {
                "format": export_format,
                "status": status,
                "category": category,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "count": len(events),
            },
        )

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        if export_format == "excel":
            content = AdminReportsService._build_excel(headers, rows, sheet_title="Events")
            filename = f"events_report_{timestamp}.xlsx"
            media_type = MEDIA_TYPE_EXCEL
        else:
            content = AdminReportsService._build_csv(headers, rows)
            filename = f"events_report_{timestamp}.csv"
            media_type = MEDIA_TYPE_CSV

        return content, filename, media_type

    # ── 3. Export Applications ─────────────────────────────────────────────────

    @staticmethod
    async def export_applications(
        db: AsyncSession,
        admin_id: str,
        *,
        export_format: Literal["csv", "excel"] = "csv",
        status: str | None = None,
        event_id: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> tuple[bytes, str, str]:
        """Export filtered application records as CSV or Excel stream."""
        AdminReportsService._validate_date_range(start_date, end_date)

        stmt = (
            select(Application)
            .options(
                selectinload(Application.volunteer),
                selectinload(Application.event).selectinload(Event.organizer),
                selectinload(Application.role),
            )
        )
        if status:
            stmt = stmt.where(Application.status == status)
        if event_id:
            stmt = stmt.where(Application.event_id == event_id)
        if start_date:
            stmt = stmt.where(Application.created_at >= start_date)
        if end_date:
            stmt = stmt.where(Application.created_at <= end_date)

        stmt = stmt.order_by(Application.created_at.desc())
        result = await db.execute(stmt)
        apps = list(result.scalars().all())

        headers = [
            "Application ID", "Volunteer ID", "Volunteer Name", "Volunteer Email",
            "Event ID", "Event Title", "Organizer ID", "Organizer Name",
            "Role Title", "Status", "Applied At", "Updated At",
        ]
        rows = [
            [
                app.id,
                app.volunteer_id,
                app.volunteer.full_name if app.volunteer else "",
                app.volunteer.email if app.volunteer else "",
                app.event_id,
                app.event.title if app.event else "",
                app.event.organizer_id if app.event else "",
                app.event.organizer.full_name if app.event and app.event.organizer else "",
                app.role.role_title if app.role else "",
                app.status,
                app.created_at.isoformat() if app.created_at else "",
                app.updated_at.isoformat() if app.updated_at else "",
            ]
            for app in apps
        ]

        await AdminReportsService._log_export_action(
            db,
            admin_id,
            ACTION_APPLICATIONS_EXPORTED,
            {
                "format": export_format,
                "status": status,
                "event_id": event_id,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "count": len(apps),
            },
        )

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        if export_format == "excel":
            content = AdminReportsService._build_excel(headers, rows, sheet_title="Applications")
            filename = f"applications_report_{timestamp}.xlsx"
            media_type = MEDIA_TYPE_EXCEL
        else:
            content = AdminReportsService._build_csv(headers, rows)
            filename = f"applications_report_{timestamp}.csv"
            media_type = MEDIA_TYPE_CSV

        return content, filename, media_type

    # ── 4. Export Certificates ─────────────────────────────────────────────────

    @staticmethod
    async def export_certificates(
        db: AsyncSession,
        admin_id: str,
        *,
        export_format: Literal["csv", "excel"] = "csv",
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> tuple[bytes, str, str]:
        """Export filtered certificate records as CSV or Excel stream."""
        AdminReportsService._validate_date_range(start_date, end_date)

        stmt = (
            select(Certificate)
            .options(
                selectinload(Certificate.application)
                .selectinload(Application.volunteer),
                selectinload(Certificate.application)
                .selectinload(Application.event),
            )
        )
        if start_date:
            stmt = stmt.where(Certificate.issued_at >= start_date)
        if end_date:
            stmt = stmt.where(Certificate.issued_at <= end_date)

        stmt = stmt.order_by(Certificate.issued_at.desc())
        result = await db.execute(stmt)
        certs = list(result.scalars().all())

        headers = [
            "Certificate ID", "Certificate Number", "Title",
            "Volunteer ID", "Volunteer Name", "Volunteer Email",
            "Event ID", "Event Title", "Issued At", "Verification URL",
        ]
        rows = [
            [
                cert.id,
                cert.certificate_number,
                cert.title,
                cert.application.volunteer_id if cert.application else "",
                cert.application.volunteer.full_name if cert.application and cert.application.volunteer else "",
                cert.application.volunteer.email if cert.application and cert.application.volunteer else "",
                cert.application.event_id if cert.application else "",
                cert.application.event.title if cert.application and cert.application.event else "",
                cert.issued_at.isoformat() if cert.issued_at else "",
                cert.verification_url or "",
            ]
            for cert in certs
        ]

        await AdminReportsService._log_export_action(
            db,
            admin_id,
            ACTION_CERTIFICATES_EXPORTED,
            {
                "format": export_format,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "count": len(certs),
            },
        )

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        if export_format == "excel":
            content = AdminReportsService._build_excel(headers, rows, sheet_title="Certificates")
            filename = f"certificates_report_{timestamp}.xlsx"
            media_type = MEDIA_TYPE_EXCEL
        else:
            content = AdminReportsService._build_csv(headers, rows)
            filename = f"certificates_report_{timestamp}.csv"
            media_type = MEDIA_TYPE_CSV

        return content, filename, media_type

    # ── 5. Summary Report ──────────────────────────────────────────────────────

    @staticmethod
    async def get_reports_summary(
        db: AsyncSession,
        admin_id: str,
    ) -> dict[str, Any]:
        """Compute aggregate summary counts across all entities and log action."""
        now = datetime.now(timezone.utc)

        # Users
        total_users = (await db.execute(select(func.count()).select_from(User))).scalar_one()
        role_counts_res = await db.execute(
            select(User.role, func.count().label("cnt")).group_by(User.role)
        )
        role_counts = {row.role: row.cnt for row in role_counts_res}

        # Events
        total_events = (
            await db.execute(select(func.count()).where(Event.deleted_at.is_(None)))
        ).scalar_one()
        upcoming = (
            await db.execute(
                select(func.count()).where(
                    Event.deleted_at.is_(None), Event.start_time > now, Event.status != "cancelled"
                )
            )
        ).scalar_one()
        ongoing = (
            await db.execute(
                select(func.count()).where(
                    Event.deleted_at.is_(None),
                    Event.start_time <= now,
                    Event.end_time >= now,
                    Event.status != "cancelled",
                )
            )
        ).scalar_one()
        completed = (
            await db.execute(
                select(func.count()).where(
                    Event.deleted_at.is_(None),
                    (Event.end_time < now) | Event.status.in_(["completed", "archived"]),
                )
            )
        ).scalar_one()
        cancelled = (
            await db.execute(
                select(func.count()).where(Event.deleted_at.is_(None), Event.status == "cancelled")
            )
        ).scalar_one()

        # Applications
        total_apps = (await db.execute(select(func.count()).select_from(Application))).scalar_one()
        app_counts_res = await db.execute(
            select(Application.status, func.count().label("cnt")).group_by(Application.status)
        )
        app_counts = {row.status: row.cnt for row in app_counts_res}

        # Certificates
        total_certs = (await db.execute(select(func.count()).select_from(Certificate))).scalar_one()

        await AdminReportsService._log_export_action(
            db, admin_id, ACTION_REPORTS_SUMMARY, {}
        )

        return {
            "users": {
                "total": total_users,
                "volunteers": role_counts.get("volunteer", 0),
                "organizers": role_counts.get("organizer", 0),
                "admins": role_counts.get("admin", 0),
            },
            "events": {
                "total": total_events,
                "upcoming": upcoming,
                "ongoing": ongoing,
                "completed": completed,
                "cancelled": cancelled,
            },
            "applications": {
                "total": total_apps,
                "pending": app_counts.get("pending", 0),
                "accepted": app_counts.get("accepted", 0),
                "rejected": app_counts.get("rejected", 0),
            },
            "certificates": {
                "total_issued": total_certs,
            },
        }
