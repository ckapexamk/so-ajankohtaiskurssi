from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.services.goal import list_user_goals
from app.services.sessions import find_user_workouts
from app.services.stats import get_user_summary

Period = Literal["week", "month"]

MAX_SESSIONS = 20
MAX_NOTE_LENGTH = 255


def period_bounds(
    period: Period,
    now: datetime | None = None,
) -> tuple[datetime, datetime]:
    """Return inclusive bounds using now's calendar date and timezone.

    Defaults to UTC, matching the database's usual timestamp timezone.
    """
    if period not in ("week", "month"):
        raise ValueError("period must be 'week' or 'month'")

    now = now or datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")

    today = now.date()

    if period == "week":
        start = today - timedelta(days=today.weekday())
        next_start = start + timedelta(days=7)
    else:
        start = date(today.year, today.month, 1)
        if today.month == 12:
            next_start = date(today.year + 1, 1, 1)
        else:
            next_start = date(today.year, today.month + 1, 1)

    start_dt = datetime.combine(start, time.min, tzinfo=now.tzinfo)
    next_start_dt = datetime.combine(next_start, time.min, tzinfo=now.tzinfo)
    return start_dt, next_start_dt - timedelta(microseconds=1)


def _summarize_actuals(session) -> list[dict]:
    totals: dict[tuple[UUID, UUID], Decimal] = {}
    counts: dict[tuple[UUID, UUID], int] = {}

    for item in session.items:
        for measurement in item.measurements:
            if measurement.actual_value is None:
                continue

            key = (item.activity_type_id, measurement.unit_type_id)
            totals[key] = totals.get(key, Decimal("0")) + measurement.actual_value
            counts[key] = counts.get(key, 0) + 1

    return [
        {
            "activity_type_id": str(activity_type_id),
            "unit_type_id": str(unit_type_id),
            "actual_value_total": float(total),
            "measurement_count": counts[(activity_type_id, unit_type_id)],
        }
        for (activity_type_id, unit_type_id), total in totals.items()
    ]


def build_context(
    *,
    period: Period,
    sessions: list[dict],
    goals: list[dict],
    stats: dict,
) -> dict:
    """Build context from user data to the AI provider."""
    if period not in ("week", "month"):
        raise ValueError("period must be 'week' or 'month'")

    # Sessions must be ordered oldest-first so the cap retains the most recent ones.
    return {
        "period": period,
        "sessions": [
            {
                "name": session["name"],
                "session_at": session["session_at"],
                "intensity": session.get("intensity"),
                "notes": (session.get("notes") or "")[:MAX_NOTE_LENGTH],
                "actuals": session.get("actuals", []),
            }
            for session in sessions[-MAX_SESSIONS:]
        ],
        "goals": [
            {
                "unit_type_id": str(goal["unit_type_id"]),
                "target_value": float(goal["target_value"]),
                "period": goal["period"],
                "activity_type_id": (
                    str(goal["activity_type_id"])
                    if goal.get("activity_type_id") is not None
                    else None
                ),
            }
            for goal in goals
        ],
        "stats": stats,
    }


def get_user_context(
    db: Session,
    user_id: UUID,
    period: Period,
    now: datetime | None = None,
) -> dict:
    from_, to = period_bounds(period, now)

    db_sessions = find_user_workouts(
        db, user_id, from_=from_, to=to, unscheduled=False
    )[-MAX_SESSIONS:]
    db_goals = list_user_goals(db, user_id, active=True)
    stats = get_user_summary(db, user_id, from_=from_, to=to)

    sessions = [
        {
            "name": session.name,
            "session_at": session.session_at.isoformat(),
            "intensity": session.intensity,
            "notes": session.notes or "",
            "actuals": _summarize_actuals(session),
        }
        for session in db_sessions
    ]

    goals = [
        {
            "unit_type_id": str(goal.unit_type_id),
            "target_value": float(goal.target_value),
            "period": goal.period,
            "activity_type_id": (
                str(goal.activity_type_id)
                if goal.activity_type_id is not None
                else None
            ),
        }
        for goal in db_goals
        if goal.period == period
    ]

    return build_context(
        period=period,
        sessions=sessions,
        goals=goals,
        stats=stats,
    )
