"""Aggregate all v1 API routers."""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    ai,
    analytics,
    appointments,
    assessments,
    auth,
    clinical,
    cms,
    content,
    messaging,
    notifications,
    payments,
    uploads,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(assessments.router)
api_router.include_router(appointments.router)
api_router.include_router(messaging.router)
api_router.include_router(clinical.router)
api_router.include_router(content.router)
api_router.include_router(cms.router)
api_router.include_router(payments.router)
api_router.include_router(notifications.router)
api_router.include_router(ai.router)
api_router.include_router(analytics.router)
api_router.include_router(admin.router)
api_router.include_router(uploads.router)
