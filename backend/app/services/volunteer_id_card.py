"""
Volunteer ID Card Business Logic Service.
Handles Volunteer Card ID generation, masking, badge calculation, and verification lookup.
"""

from datetime import datetime, timezone

import structlog
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError, ResourceNotFoundError
from app.models.application import Application
from app.models.user import User
from app.schemas.volunteer_id_card import (
    PublicVolunteerVerificationData,
    VolunteerIDCardData,
)

logger = structlog.get_logger(__name__)


class VolunteerIDCardService:
    """Service handling Digital Volunteer ID Card operations."""

    @staticmethod
    def mask_email(email: str) -> str:
        """Mask email address (e.g., yash@gmail.com -> ya***@gmail.com)."""
        if not email or "@" not in email:
            return email
        name, domain = email.split("@", 1)
        if len(name) <= 2:
            prefix = name
        else:
            prefix = name[:2]
        return f"{prefix}***@{domain}"

    @staticmethod
    def mask_phone(phone: str | None) -> str | None:
        """Mask phone number (e.g., +91 9876543210 -> +91 98******10)."""
        if not phone:
            return None
        cleaned = phone.strip()
        if len(cleaned) <= 6:
            return f"{cleaned[:2]}***"
        
        # Keep first 5 characters and last 2 characters
        first_part = cleaned[:5]
        last_part = cleaned[-2:]
        masked_len = max(len(cleaned) - 7, 4)
        return f"{first_part}{'*' * masked_len}{last_part}"

    @staticmethod
    def calculate_badge(completed_events_count: int) -> str:
        """Return achievement badge level based on completed volunteering count."""
        if completed_events_count < 3:
            return "Bronze"
        elif completed_events_count <= 7:
            return "Silver"
        elif completed_events_count <= 15:
            return "Gold"
        else:
            return "Platinum"

    @staticmethod
    async def get_or_generate_volunteer_id(db: AsyncSession, user: User) -> str:
        """Fetch existing volunteer_card_id or generate unique permanent VOL-YYYY-000001 ID."""
        if user.volunteer_card_id:
            return user.volunteer_card_id

        year = user.created_at.year if user.created_at else datetime.now(timezone.utc).year
        prefix = f"VOL-{year}-"

        # Find max existing sequence for the year
        result = await db.execute(
            select(func.count(User.id)).where(User.volunteer_card_id.like(f"{prefix}%"))
        )
        count_existing = result.scalar_one()
        seq = count_existing + 1
        new_card_id = f"{prefix}{seq:06d}"

        # Guarantee uniqueness in case of conflict
        check_res = await db.execute(
            select(User).where(User.volunteer_card_id == new_card_id)
        )
        if check_res.scalar_one_or_none():
            # If collision occurs, find next available sequence
            all_cards_res = await db.execute(
                select(User.volunteer_card_id).where(User.volunteer_card_id.like(f"{prefix}%"))
            )
            existing_ids = {r for r in all_cards_res.scalars().all() if r}
            while new_card_id in existing_ids:
                seq += 1
                new_card_id = f"{prefix}{seq:06d}"

        user.volunteer_card_id = new_card_id
        db.add(user)
        await db.flush()
        return new_card_id

    @staticmethod
    async def get_volunteer_id_card(
        db: AsyncSession, user: User
    ) -> VolunteerIDCardData:
        """Generate and return digital ID card data for a verified volunteer."""
        if user.role != "volunteer":
            raise AuthorizationError(
                "Digital Volunteer ID cards are only available for volunteers.",
                code="VOLUNTEER_ROLE_REQUIRED",
            )

        if not user.is_active:
            raise AuthorizationError(
                "Volunteer account is inactive.",
                code="ACCOUNT_INACTIVE",
            )

        if not user.is_verified:
            raise AuthorizationError(
                "Only verified volunteers can access a digital ID card. Please verify your email first.",
                code="ACCOUNT_NOT_VERIFIED",
            )

        volunteer_card_id = await VolunteerIDCardService.get_or_generate_volunteer_id(db, user)

        # Count completed/accepted volunteer applications for badge calculation
        app_count_res = await db.execute(
            select(func.count(Application.id)).where(
                Application.volunteer_id == user.id,
                Application.status.in_(["accepted", "completed"]),
            )
        )
        completed_count = app_count_res.scalar_one()
        badge = VolunteerIDCardService.calculate_badge(completed_count)

        member_since = (
            user.created_at.strftime("%Y-%m-%d")
            if user.created_at
            else datetime.now(timezone.utc).strftime("%Y-%m-%d")
        )

        masked_email = VolunteerIDCardService.mask_email(user.email)
        masked_phone = VolunteerIDCardService.mask_phone(user.phone)
        qr_code_url = f"https://voluntra.com/verify/{volunteer_card_id}"

        return VolunteerIDCardData(
            volunteer_id=volunteer_card_id,
            full_name=user.full_name,
            profile_photo=user.profile_image_url,
            email=masked_email,
            phone=masked_phone,
            role="Volunteer",
            status="Verified",
            member_since=member_since,
            badge=badge,
            qr_code_url=qr_code_url,
        )

    @staticmethod
    async def get_public_verification(
        db: AsyncSession, volunteer_id: str
    ) -> PublicVolunteerVerificationData:
        """Fetch safe public verification data for a volunteer ID or UUID."""
        stmt = select(User).where(
            (User.volunteer_card_id == volunteer_id) | (User.id == volunteer_id),
            User.role == "volunteer",
            User.deleted_at.is_(None),
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            raise ResourceNotFoundError("Volunteer ID card")

        if not user.is_verified or not user.is_active:
            raise AuthorizationError(
                "Volunteer card is unverified or inactive.",
                code="VOLUNTEER_CARD_UNAVAILABLE",
            )

        volunteer_card_id = await VolunteerIDCardService.get_or_generate_volunteer_id(db, user)

        # Count completed applications for badge
        app_count_res = await db.execute(
            select(func.count(Application.id)).where(
                Application.volunteer_id == user.id,
                Application.status.in_(["accepted", "completed"]),
            )
        )
        completed_count = app_count_res.scalar_one()
        badge = VolunteerIDCardService.calculate_badge(completed_count)

        member_since = (
            user.created_at.strftime("%Y-%m-%d")
            if user.created_at
            else datetime.now(timezone.utc).strftime("%Y-%m-%d")
        )

        return PublicVolunteerVerificationData(
            volunteer_id=volunteer_card_id,
            full_name=user.full_name,
            profile_photo=user.profile_image_url,
            role="Volunteer",
            status="Verified",
            member_since=member_since,
            badge=badge,
        )
