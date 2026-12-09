"""
Admin Audit Logs & Activity Timeline Service — Phase 9.8.

Provides search, filtering, pagination, single entry retrieval,
activity timeline formatting, CSV/Excel export, and audit tracking.
"""

import csv
import io
from datetime import datetime, timezone
from typing import Any, Literal

import openpyxl
import openpyxl.utils
import structlog
from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased, selectinload

from app.models.audit_log import AuditLog
from app.models.event import Event
from app.models.user import User

logger = structlog.get_logger(__name__)

ACTION_AUDIT_LOGS_EXPORTED = "audit_logs_exported"

MEDIA_TYPE_CSV = "text/csv; charset=utf-8"
MEDIA_TYPE_EXCEL = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class AdminAuditService:
    """Static async methods for admin audit log management and activity timeline."""

    @staticmethod
    def _determine_resource_info(log: AuditLog) -> tuple[str, str | None, str | None]:
        """Derive (resource_type, resource_id, target_name) for an audit log entry."""
        if log.target_event_id:
            res_type = "event"
            res_id = log.target_event_id
            name = log.target_event.title if log.target_event else None
        elif log.target_user_id:
            user_role = log.target_user.role if log.target_user else "user"
            res_type = user_role
            res_id = log.target_user_id
            name = log.target_user.full_name if log.target_user else None
        else:
            action = log.action or ""
            if action.startswith("user_"):
                res_type = "user"
            elif action.startswith("organizer_"):
                res_type = "organizer"
            elif action.startswith("volunteer_"):
                res_type = "volunteer"
            elif action.startswith("event_"):
                res_type = "event"
            elif "report" in action or "export" in action:
                res_type = "report"
            elif "dashboard" in action:
                res_type = "dashboard"
            elif "cert" in action:
                res_type = "certificate"
            else:
                res_type = "system"
            res_id = None
            name = None

        return res_type, res_id, name

    @staticmethod
    def _format_activity_title(action: str) -> str:
        """Convert snake_case action string into human readable title."""
        words = action.replace("_", " ").title().split()
        return " ".join(words)

    # ── 1. Query / List Audit Logs ─────────────────────────────────────────────

    @staticmethod
    async def get_audit_logs(
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        action: str | None = None,
        resource_type: str | None = None,
        admin_id: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        sort_dir: Literal["desc", "asc"] = "desc",
    ) -> tuple[list[dict[str, Any]], int]:
        """Fetch filtered and paginated audit logs."""
        if start_date and end_date and start_date > end_date:
            raise HTTPException(
                status_code=422,
                detail="Invalid date range: start_date cannot be after end_date.",
            )

        admin_alias = aliased(User, name="admin_user")
        target_user_alias = aliased(User, name="target_user_alias")

        stmt = (
            select(AuditLog)
            .outerjoin(admin_alias, AuditLog.admin_id == admin_alias.id)
            .outerjoin(target_user_alias, AuditLog.target_user_id == target_user_alias.id)
            .outerjoin(AuditLog.target_event)
            .options(
                selectinload(AuditLog.admin),
                selectinload(AuditLog.target_user),
                selectinload(AuditLog.target_event),
            )
        )

        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    admin_alias.full_name.ilike(pattern),
                    admin_alias.email.ilike(pattern),
                    target_user_alias.full_name.ilike(pattern),
                    target_user_alias.email.ilike(pattern),
                    AuditLog.action.ilike(pattern),
                    Event.title.ilike(pattern),
                )
            )

        if action:
            stmt = stmt.where(AuditLog.action.ilike(f"%{action.strip()}%"))

        if admin_id:
            stmt = stmt.where(AuditLog.admin_id == admin_id)

        if start_date:
            stmt = stmt.where(AuditLog.created_at >= start_date)

        if end_date:
            stmt = stmt.where(AuditLog.created_at <= end_date)

        if resource_type:
            rt = resource_type.strip().lower()
            if rt == "event":
                stmt = stmt.where(
                    or_(AuditLog.target_event_id.isnot(None), AuditLog.action.ilike("event_%"))
                )
            elif rt in ("user", "volunteer", "organizer"):
                stmt = stmt.where(
                    or_(
                        AuditLog.target_user_id.isnot(None),
                        AuditLog.action.ilike(f"{rt}_%"),
                        AuditLog.action.ilike("user_%"),
                    )
                )

        # Count total
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_res = await db.execute(count_stmt)
        total: int = total_res.scalar_one()

        # Order & Paginate
        if sort_dir == "asc":
            stmt = stmt.order_by(AuditLog.created_at.asc())
        else:
            stmt = stmt.order_by(AuditLog.created_at.desc())

        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        logs = list(result.scalars().all())

        rows: list[dict[str, Any]] = []
        for log in logs:
            res_type, res_id, target_name = AdminAuditService._determine_resource_info(log)
            rows.append({
                "id": log.id,
                "admin_id": log.admin_id,
                "admin_name": log.admin.full_name if log.admin else None,
                "admin_email": log.admin.email if log.admin else None,
                "action": log.action,
                "resource_type": res_type,
                "resource_id": res_id,
                "target_name": target_name,
                "created_at": log.created_at,
            })

        return rows, total

    # ── 2. Get Single Audit Log ────────────────────────────────────────────────

    @staticmethod
    async def get_audit_log_by_id(
        db: AsyncSession,
        log_id: str,
    ) -> dict[str, Any]:
        """Fetch complete detail for a single audit log entry."""
        stmt = (
            select(AuditLog)
            .options(
                selectinload(AuditLog.admin),
                selectinload(AuditLog.target_user),
                selectinload(AuditLog.target_event),
            )
            .where(AuditLog.id == log_id)
        )
        result = await db.execute(stmt)
        log = result.scalar_one_or_none()

        if not log:
            raise HTTPException(status_code=404, detail=f"Audit log entry '{log_id}' not found.")

        res_type, res_id, _ = AdminAuditService._determine_resource_info(log)

        return {
            "id": log.id,
            "action": log.action,
            "resource_type": res_type,
            "resource_id": res_id,
            "admin_id": log.admin_id,
            "admin": {
                "id": log.admin.id,
                "full_name": log.admin.full_name,
                "email": log.admin.email,
            } if log.admin else None,
            "target_user_id": log.target_user_id,
            "target_user": {
                "id": log.target_user.id,
                "full_name": log.target_user.full_name,
                "email": log.target_user.email,
                "role": log.target_user.role,
            } if log.target_user else None,
            "target_event_id": log.target_event_id,
            "target_event": {
                "id": log.target_event.id,
                "title": log.target_event.title,
                "status": log.target_event.status,
            } if log.target_event else None,
            "detail": log.detail,
            "created_at": log.created_at,
        }

    # ── 3. Platform Activity Timeline ──────────────────────────────────────────

    @staticmethod
    async def get_activity_timeline(
        db: AsyncSession,
        *,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[dict[str, Any]], int]:
        """Fetch platform activity timeline entries ordered newest first."""
        stmt = (
            select(AuditLog)
            .options(
                selectinload(AuditLog.admin),
                selectinload(AuditLog.target_user),
                selectinload(AuditLog.target_event),
            )
            .order_by(AuditLog.created_at.desc())
        )

        count_stmt = select(func.count()).select_from(AuditLog)
        total_res = await db.execute(count_stmt)
        total: int = total_res.scalar_one()

        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)

        result = await db.execute(stmt)
        logs = list(result.scalars().all())

        items: list[dict[str, Any]] = []
        for log in logs:
            _, _, target_name = AdminAuditService._determine_resource_info(log)
            title = AdminAuditService._format_activity_title(log.action)
            actor = log.admin.full_name if log.admin else "System"

            items.append({
                "id": log.id,
                "action": log.action,
                "title": title,
                "description": f"{actor} performed {title.lower()}.",
                "actor_name": actor,
                "target_name": target_name,
                "timestamp": log.created_at,
                "detail": log.detail,
            })

        return items, total

    # ── 4. Export Audit Logs ───────────────────────────────────────────────────

    @staticmethod
    async def export_audit_logs(
        db: AsyncSession,
        admin_id: str,
        *,
        export_format: Literal["csv", "excel"] = "csv",
        search: str | None = None,
        action: str | None = None,
        resource_type: str | None = None,
        target_admin_id: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> tuple[bytes, str, str]:
        """Export audit logs to CSV or Excel file."""
        rows_data, _ = await AdminAuditService.get_audit_logs(
            db,
            page=1,
            page_size=10000,
            search=search,
            action=action,
            resource_type=resource_type,
            admin_id=target_admin_id,
            start_date=start_date,
            end_date=end_date,
            sort_dir="desc",
        )

        headers = [
            "Log ID", "Admin ID", "Admin Name", "Admin Email", "Action",
            "Resource Type", "Resource ID", "Target Name", "Timestamp",
        ]
        rows = [
            [
                r["id"],
                r["admin_id"],
                r["admin_name"] or "",
                r["admin_email"] or "",
                r["action"],
                r["resource_type"] or "",
                r["resource_id"] or "",
                r["target_name"] or "",
                r["created_at"].isoformat() if r["created_at"] else "",
            ]
            for r in rows_data
        ]

        # Audit log for export action itself
        log_entry = AuditLog(
            admin_id=admin_id,
            action=ACTION_AUDIT_LOGS_EXPORTED,
            detail={
                "format": export_format,
                "search": search,
                "action_filter": action,
                "resource_type": resource_type,
                "count": len(rows_data),
            },
        )
        db.add(log_entry)
        await db.flush()

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        if export_format == "excel":
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Audit Logs"
            ws.append(headers)
            for row in rows:
                ws.append([str(v) if v is not None else "" for v in row])

            for col in ws.columns:
                max_len = max((len(str(cell.value or "")) for cell in col), default=10)
                col_letter = openpyxl.utils.get_column_letter(col[0].column)
                ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

            buffer = io.BytesIO()
            wb.save(buffer)
            buffer.seek(0)
            content = buffer.getvalue()
            filename = f"audit_logs_report_{timestamp}.xlsx"
            media_type = MEDIA_TYPE_EXCEL
        else:
            output = io.StringIO()
            output.write("\ufeff")  # UTF-8 BOM
            writer = csv.writer(output)
            writer.writerow(headers)
            for row in rows:
                writer.writerow([str(v) if v is not None else "" for v in row])
            content = output.getvalue().encode("utf-8")
            filename = f"audit_logs_report_{timestamp}.csv"
            media_type = MEDIA_TYPE_CSV

        return content, filename, media_type
