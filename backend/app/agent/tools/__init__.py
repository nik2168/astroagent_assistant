import json

from langchain_core.tools import tool

from app.agent.tools.birth_chart import compute_birth_chart_impl
from app.agent.tools.geocode import geocode_place
from app.agent.tools.knowledge import knowledge_lookup
from app.agent.tools.transits import get_daily_transits


@tool
def compute_birth_chart(
    birth_date: str,
    birth_time: str,
    latitude: float,
    longitude: float,
    timezone: str,
) -> str:
    """Compute natal chart with real ephemeris. birth_date YYYY-MM-DD, birth_time HH:MM or empty for noon chart."""
    bt = birth_time.strip() if birth_time and birth_time.strip() else None
    result = compute_birth_chart_impl(birth_date, bt, latitude, longitude, timezone)
    return json.dumps(result)


ALL_TOOLS = [geocode_place, compute_birth_chart, get_daily_transits, knowledge_lookup]

TOOL_NAME_MAP = {t.name: t for t in ALL_TOOLS}
