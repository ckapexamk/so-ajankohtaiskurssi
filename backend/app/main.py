from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from starlette.middleware.sessions import SessionMiddleware
from app.admin import sqladmin

from app.api.health import router as health_router
from app.api.ai import router as ai_router
from app.api.auth import router as auth_router
from app.api.sessions import router as workout_session_router
from app.api.plans import router as workout_plan_router
from app.api.activity_type import router as activity_router
from app.api.goals import router as goals_router
from app.api.calendar import router as calendar_router
from app.api.stats import router as stats_router
from app.core.config import get_settings
from app.db.session import get_db


settings = get_settings()
session = get_db()

app = FastAPI(title="Excercise Progress Tracker")
app.state.settings = settings

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowlist,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.sqladmin_secret_key,
)

app.include_router(auth_router)
app.include_router(health_router)
app.include_router(ai_router)
app.include_router(workout_session_router)
app.include_router(workout_plan_router)
app.include_router(activity_router)
app.include_router(goals_router)
app.include_router(calendar_router)
app.include_router(stats_router)
sqladmin(app)