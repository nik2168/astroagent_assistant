import json
from functools import lru_cache

from geopy.geocoders import Nominatim
from langchain_core.tools import tool
from timezonefinder import TimezoneFinder


@lru_cache(maxsize=1)
def _geolocator() -> Nominatim:
    return Nominatim(user_agent="astroagent-aradhana/0.1")


@lru_cache(maxsize=1)
def _tz_finder() -> TimezoneFinder:
    return TimezoneFinder()


def geocode_place_impl(place: str) -> dict:
    if not place or not place.strip():
        return {"error": "Place name is required."}
    try:
        location = _geolocator().geocode(place.strip(), timeout=10)
        if not location:
            return {"error": f"Could not find location: {place}"}
        tz = _tz_finder().timezone_at(lat=location.latitude, lng=location.longitude)
        if not tz:
            return {"error": f"Could not determine timezone for: {place}"}
        return {
            "place": place.strip(),
            "latitude": round(location.latitude, 6),
            "longitude": round(location.longitude, 6),
            "timezone": tz,
            "display_name": location.address,
        }
    except Exception as e:
        return {"error": f"Geocoding failed: {e}"}


@tool
def geocode_place(place: str) -> str:
    """Resolve a place name to latitude, longitude, and IANA timezone."""
    return json.dumps(geocode_place_impl(place))
