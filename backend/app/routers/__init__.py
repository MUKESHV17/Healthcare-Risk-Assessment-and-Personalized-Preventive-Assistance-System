"""API routers package."""

from app.routers.admin import router as admin_router
from app.routers.appointments import router as appointments_router
from app.routers.assessments import router as assessments_router
from app.routers.auth import router as auth_router
from app.routers.health import router as health_router
from app.routers.hospitals import router as hospitals_router
from app.routers.ocr import router as ocr_router
from app.routers.reference import router as reference_router
from app.routers.trends import router as trends_router
from app.routers.users import router as users_router

__all__ = [
    "health_router",
    "auth_router",
    "users_router",
    "assessments_router",
    "trends_router",
    "admin_router",
    "ocr_router",
    "reference_router",
    "hospitals_router",
    "appointments_router",
]
