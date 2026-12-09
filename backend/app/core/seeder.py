"""
Bootstrap Admin Seeder.

Encapsulates the idempotent logic for creating the default admin account.
Called both at application startup (lifespan) and from the standalone
scripts/seed_admin.py CLI tool.

Credentials can be overridden via environment variables:
  ADMIN_EMAIL    – default: admin@voluntra.com
  ADMIN_PASSWORD – default: Admin@123
  ADMIN_NAME     – default: Super Admin
"""

import os

import structlog
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.security import get_password_hash
from app.models.user import User

logger = structlog.get_logger(__name__)

ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@voluntra.com")
ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin@123")
ADMIN_NAME: str = os.getenv("ADMIN_NAME", "Super Admin")


async def seed_bootstrap_admin() -> None:
    """Idempotently create the default admin account.

    Safe to call multiple times — if an admin with the configured email
    already exists, the function exits immediately without any DB writes.
    """
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.email == ADMIN_EMAIL.lower())
        )
        existing = result.scalar_one_or_none()

        if existing is not None:
            logger.debug(
                "bootstrap_admin_already_exists",
                email=ADMIN_EMAIL,
                role=existing.role,
            )
            return

        admin = User(
            email=ADMIN_EMAIL.lower(),
            hashed_password=get_password_hash(ADMIN_PASSWORD),
            full_name=ADMIN_NAME,
            role="admin",
            is_active=True,
            is_verified=True,  # Admin bypasses email verification
        )
        session.add(admin)
        await session.commit()
        await session.refresh(admin)

        logger.info(
            "bootstrap_admin_created",
            id=admin.id,
            email=admin.email,
            name=admin.full_name,
        )
