from fastapi import APIRouter

from app.admin.router import router as admin_router
from app.calendar.router import router as calendar_router
from app.events.router import router as events_router
from app.ingestion.router import router as submissions_router
from app.organisations.router import router as organisations_router
from app.recommendations.router import router as recommendations_router

api_router = APIRouter()

# Contract: .agents/specs/02-api-contract.md. The feed router goes first so POST /events/feed
# is matched before the /events/{event_id} routes.
api_router.include_router(recommendations_router)
api_router.include_router(events_router)
api_router.include_router(calendar_router)
api_router.include_router(organisations_router)
api_router.include_router(submissions_router)
api_router.include_router(admin_router)
