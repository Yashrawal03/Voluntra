"""
Service layer for managing notifications.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification


class NotificationService:
    @staticmethod
    async def create_notification(
        db: AsyncSession,
        user_id: str,
        type: str,
        title: str,
        message: str,
        link: str | None = None,
    ) -> Notification:
        """Create a single notification."""
        notification = Notification(
            user_id=user_id,
            type=type,
            title=title,
            message=message,
            link=link,
        )
        db.add(notification)
        # We don't commit here in the service to allow caller to handle transactions,
        # but for simplicity if called standalone, we can flush.
        await db.flush()
        return notification

    @staticmethod
    async def create_bulk_notifications(
        db: AsyncSession,
        user_ids: list[str],
        type: str,
        title: str,
        message: str,
        link: str | None = None,
    ) -> list[Notification]:
        """Create identical notifications for multiple users."""
        if not user_ids:
            return []

        notifications = [
            Notification(
                user_id=uid,
                type=type,
                title=title,
                message=message,
                link=link,
            )
            for uid in user_ids
        ]
        db.add_all(notifications)
        await db.flush()
        return notifications
