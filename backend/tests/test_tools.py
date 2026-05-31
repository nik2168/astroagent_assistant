import json

import pytest

from app.agent.tools.birth_chart import compute_birth_chart_impl
from app.agent.tools.geocode import geocode_place_impl
from app.agent.tools.knowledge import knowledge_lookup_impl
from app.agent.tools.transits import get_daily_transits_impl


def test_compute_birth_chart_sun_sign():
    chart = compute_birth_chart_impl(
        "1995-08-15", "14:30", 19.076, 72.8777, "Asia/Kolkata"
    )
    assert "error" not in chart
    assert chart["planets"]["Sun"]["sign"] == "Leo"


def test_compute_birth_chart_invalid_date():
    chart = compute_birth_chart_impl(
        "1990-02-30", "10:00", 28.6139, 77.209, "Asia/Kolkata"
    )
    assert "error" in chart


def test_compute_birth_chart_time_unknown():
    chart = compute_birth_chart_impl(
        "1985-12-25", None, 12.9716, 77.5946, "Asia/Kolkata"
    )
    assert chart.get("time_unknown") is True


def test_geocode_invalid_place():
    result = geocode_place_impl("XyzzyNonexistentPlace12345")
    assert "error" in result


def test_knowledge_lookup():
    result = knowledge_lookup_impl("Saturn discipline")
    assert "results" in result
    assert len(result["results"]) > 0


def test_daily_transits():
    natal = compute_birth_chart_impl(
        "1995-08-15", "14:30", 19.076, 72.8777, "Asia/Kolkata"
    )
    transits = get_daily_transits_impl("2026-05-31", natal)
    assert "transiting_planets" in transits
    assert "aspects_to_natal" in transits


def test_chart_sun_longitude_j2000():
    chart = compute_birth_chart_impl("2000-01-01", "12:00", 0.0, 0.0, "UTC")
    sun_lon = chart["planets"]["Sun"]["longitude"]
    assert 280.0 <= sun_lon <= 285.0
