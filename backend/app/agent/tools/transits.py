import json
from datetime import datetime

import swisseph as swe
from langchain_core.tools import tool

from app.agent.tools.birth_chart import PLANETS, _longitude_to_sign, compute_birth_chart_impl

ASPECTS = {
    "conjunction": (0, 8),
    "sextile": (60, 6),
    "square": (90, 8),
    "trine": (120, 8),
    "opposition": (180, 8),
}


def _aspect_between(lon1: float, lon2: float) -> list[dict]:
    diff = abs((lon1 - lon2 + 180) % 360 - 180)
    found = []
    for name, (angle, orb) in ASPECTS.items():
        delta = abs(diff - angle)
        if delta <= orb:
            found.append({"aspect": name, "orb": round(delta, 2)})
    return found


def get_daily_transits_impl(transit_date: str, natal_chart: dict) -> dict:
    try:
        dt = datetime.strptime(transit_date, "%Y-%m-%d")
    except ValueError:
        return {"error": "Invalid date. Use YYYY-MM-DD."}

    if "error" in natal_chart:
        return {"error": "Invalid natal chart provided."}

    jd = swe.julday(dt.year, dt.month, dt.day, 12.0)
    transits = {}
    for name, pid in PLANETS.items():
        result, _ = swe.calc_ut(jd, pid)
        transits[name] = _longitude_to_sign(result[0])

    natal_planets = natal_chart.get("planets", {})
    aspects_to_natal = []
    for t_name, t_data in transits.items():
        for n_name, n_data in natal_planets.items():
            aspects = _aspect_between(t_data["longitude"], n_data["longitude"])
            for asp in aspects:
                aspects_to_natal.append(
                    {
                        "transit_planet": t_name,
                        "natal_planet": n_name,
                        "aspect": asp["aspect"],
                        "orb": asp["orb"],
                    }
                )

    return {
        "transit_date": transit_date,
        "transiting_planets": transits,
        "aspects_to_natal": aspects_to_natal[:30],
        "summary_count": len(aspects_to_natal),
    }


@tool
def get_daily_transits(transit_date: str, natal_chart_json: str) -> str:
    """Fetch current planetary transits for a date and relate them to the user's natal chart JSON."""
    try:
        natal = json.loads(natal_chart_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "natal_chart_json must be valid JSON."})
    return json.dumps(get_daily_transits_impl(transit_date, natal))
