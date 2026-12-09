"""
Bootstrap Admin CLI Script
============================
Creates the default admin account if one does not already exist.
Delegates all logic to app.core.seeder.seed_bootstrap_admin (shared with
the FastAPI startup lifespan) so behaviour is identical in both contexts.

Usage (from the `backend/` directory with the venv active):
    python scripts/seed_admin.py

Default credentials (override via env vars):
    ADMIN_EMAIL    – default: admin@voluntra.com
    ADMIN_PASSWORD – default: Admin@123
    ADMIN_NAME     – default: Super Admin
"""

import asyncio
import os
import sys

# ── Make sure `app` is importable when running from backend/ ──────────────────
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import engine
from app.core.seeder import seed_bootstrap_admin


async def main() -> None:
    await seed_bootstrap_admin()
    await engine.dispose()  # Cleanly close asyncpg connections before loop exits


if __name__ == "__main__":
    asyncio.run(main())
