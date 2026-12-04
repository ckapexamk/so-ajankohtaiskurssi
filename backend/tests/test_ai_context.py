import json
from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.services.ai import context


def test_period_bounds() -> None:
    now = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)

    assert context.period_bounds("week", now) == (
        datetime(2026, 11, 30, tzinfo=timezone.utc),
        datetime(2026, 12, 6, 23, 59, 59, 999999, tzinfo=timezone.utc),
    )
    assert context.period_bounds("month", now) == (
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        datetime(2026, 12, 31, 23, 59, 59, 999999, tzinfo=timezone.utc),
    )


@pytest.mark.parametrize(
    ("period", "now", "message"),
    [
        ("year", datetime(2026, 12, 3, tzinfo=timezone.utc), "period"),
        ("week", datetime(2026, 12, 3), "timezone-aware"),
    ],
)
def test_period_bounds_input(
    period: str,
    now: datetime,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        context.period_bounds(period, now)  # type: ignore[arg-type]


def test_build_context() -> None:
    sessions = [
        {
            "name": f"session-{index}",
            "session_at": f"2026-12-{index + 1:02d}T12:00:00+00:00",
            "notes": "n" * 300,
            "actuals": [],
        }
        for index in range(25)
    ]

    packed = context.build_context(
        period="week",
        sessions=sessions,
        goals=[],
        stats={"session_count": 25},
    )

    assert len(packed["sessions"]) == context.MAX_SESSIONS
    assert packed["sessions"][0]["name"] == "session-5"
    assert len(packed["sessions"][0]["notes"]) == context.MAX_NOTE_LENGTH
    json.dumps(packed)


def test_get_user_context(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_id = uuid4()
    activity_type_id = uuid4()
    unit_type_id = uuid4()
    other_unit_type_id = uuid4()
    session = SimpleNamespace(
        name="Run",
        session_at=datetime(2026, 12, 2, 8, tzinfo=timezone.utc),
        intensity=4,
        notes="Easy pace",
        items=[
            SimpleNamespace(
                activity_type_id=activity_type_id,
                measurements=[
                    SimpleNamespace(
                        unit_type_id=unit_type_id,
                        actual_value=Decimal("3.5"),
                    ),
                    SimpleNamespace(
                        unit_type_id=unit_type_id,
                        actual_value=Decimal("2.5"),
                    ),
                    SimpleNamespace(
                        unit_type_id=unit_type_id,
                        actual_value=None,
                    ),
                ],
            ),
            SimpleNamespace(
                activity_type_id=activity_type_id,
                measurements=[
                    SimpleNamespace(
                        unit_type_id=other_unit_type_id,
                        actual_value=Decimal("30"),
                    ),
                ],
            ),
        ],
    )
    goal = SimpleNamespace(
        unit_type_id=unit_type_id,
        target_value=Decimal("100"),
        period="week",
        activity_type_id=None,
    )
    captured: dict[str, object] = {}

    def find_sessions(
        db,
        requested_user_id,
        *,
        from_,
        to,
        unscheduled,
    ):
        captured["session_query"] = (
            requested_user_id,
            from_,
            to,
            unscheduled,
        )
        return [session]

    def find_goals(db, requested_user_id, *, active):
        captured["goal_query"] = (requested_user_id, active)
        return [goal]

    def find_summary(db, requested_user_id, *, from_, to):
        captured["stats_query"] = (requested_user_id, from_, to)
        return {"session_count": 1}

    monkeypatch.setattr(context, "find_user_workouts", find_sessions)
    monkeypatch.setattr(context, "list_user_goals", find_goals)
    monkeypatch.setattr(context, "get_user_summary", find_summary)

    now = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
    packed = context.get_user_context(object(), user_id, "week", now)
    expected_bounds = context.period_bounds("week", now)

    assert captured["session_query"] == (
        user_id,
        *expected_bounds,
        False,
    )
    assert captured["goal_query"] == (user_id, True)
    assert captured["stats_query"] == (user_id, *expected_bounds)
    assert packed["sessions"][0]["actuals"] == [
        {
            "activity_type_id": str(activity_type_id),
            "unit_type_id": str(unit_type_id),
            "actual_value_total": 6.0,
            "measurement_count": 2,
        },
        {
            "activity_type_id": str(activity_type_id),
            "unit_type_id": str(other_unit_type_id),
            "actual_value_total": 30.0,
            "measurement_count": 1,
        },
    ]
    assert packed["goals"][0]["unit_type_id"] == str(unit_type_id)
    json.dumps(packed)


def test_get_user_context_invalid_period(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unexpected_query(*args, **kwargs):
        pytest.fail("database service called for invalid period")

    monkeypatch.setattr(context, "find_user_workouts", unexpected_query)
    monkeypatch.setattr(context, "list_user_goals", unexpected_query)
    monkeypatch.setattr(context, "get_user_summary", unexpected_query)

    with pytest.raises(ValueError, match="period"):
        context.get_user_context(object(), uuid4(), "year")  # type: ignore[arg-type]