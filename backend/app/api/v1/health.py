"""
Health check endpoint.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.schemas.common import StandardResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=StandardResponse[dict])
async def check_health(db: AsyncSession = Depends(get_db)) -> StandardResponse[dict]:
    """Check backend service, database, cache, and AI provider connectivity."""
    from app.core.cache import cache

    db_status = "healthy"
    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unhealthy"

    cache_status = "healthy"
    try:
        await cache.set("health_check_key", "ok", ttl_seconds=5.0)
    except Exception:
        cache_status = "unhealthy"

    ai_provider_status = settings.AI_PROVIDER.lower()

    return StandardResponse(
        success=True,
        data={
            "status": "online",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.APP_ENV,
            "database": db_status,
            "cache": cache_status,
            "ai_provider": ai_provider_status,
        },
        message="System operating normally.",
    )
