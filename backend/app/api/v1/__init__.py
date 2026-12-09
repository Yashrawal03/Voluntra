"""
API v1 Router Aggregator.
"""

from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.ai import router as ai_router
from app.api.v1.applications import router as applications_router
from app.api.v1.auth import router as auth_router
from app.api.v1.certificates import router as certificates_router
from app.api.v1.events import router as events_router
from app.api.v1.health import router as health_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.users import router as users_router
from app.api.v1.verify import router as verify_router
from app.api.v1.volunteer import router as volunteer_router

router = APIRouter()

router.include_router(health_router)
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(events_router)
router.include_router(applications_router)
router.include_router(certificates_router)
router.include_router(notifications_router)
router.include_router(volunteer_router)
router.include_router(verify_router)
router.include_router(admin_router)
router.include_router(ai_router)
