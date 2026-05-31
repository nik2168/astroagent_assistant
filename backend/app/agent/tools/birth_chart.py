import json
from datetime import datetime

import swisseph as swe

SIGNS = [
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
]

PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mercury": swe.MERCURY,
    "Venus": swe.VENUS,
    "Mars": swe.MARS,
    "Jupiter": swe.JUPITER,
    "Saturn": swe.SATURN,
    "Uranus": swe.URANUS,
    "Neptune": swe.NEPTUNE,
    "Pluto": swe.PLUTO,
}


def _longitude_to_sign(lon: float) -> dict:
    lon = lon % 360
    sign_idx = int(lon // 30)
    degree_in_sign = lon % 30
    return {
        "longitude": round(lon, 4),
        "sign": SIGNS[sign_idx],
        "degree_in_sign": round(degree_in_sign, 4),
    }


def _parse_birth_datetime(birth_date: str, birth_time: str | None) -> tuple[datetime | None, str | None]:
    try:
        date_part = datetime.strptime(birth_date, "%Y-%m-%d")
    except ValueError:
        return None, "Invalid birth date. Use YYYY-MM-DD."
    if birth_time:
        try:
            time_part = datetime.strptime(birth_time, "%H:%M").time()
            return datetime.combine(date_part.date(), time_part), None
        except ValueError:
            return None, "Invalid birth time. Use HH:MM (24-hour)."
    return datetime.combine(date_part.date(), datetime.strptime("12:00", "%H:%M").time()), None


def _local_to_utc_jd(
    dt: datetime, timezone: str, latitude: float, longitude: float
) -> tuple[float, str | None]:
    try:
        import zoneinfo

        tz = zoneinfo.ZoneInfo(timezone)
        local = dt.replace(tzinfo=tz)
        utc = local.astimezone(zoneinfo.ZoneInfo("UTC"))
        hour = utc.hour + utc.minute / 60.0 + utc.second / 3600.0
        jd = swe.julday(utc.year, utc.month, utc.day, hour)
        return jd, None
    except Exception as e:
        return 0.0, f"Timezone conversion failed: {e}"


def compute_birth_chart_impl(
    birth_date: str,
    birth_time: str | None,
    latitude: float,
    longitude: float,
    timezone: str,
    *,
    time_unknown: bool = False,
) -> dict:
    dt, err = _parse_birth_datetime(birth_date, birth_time)
    if err:
        return {"error": err}
    if dt is None:
        return {"error": "Could not parse birth datetime."}

    if dt.year < 1800 or dt.year > 2100:
        return {"error": "Birth year must be between 1800 and 2100."}
    today = datetime.utcnow().date()
    if dt.date() > today:
        return {"error": "Birth date cannot be in the future."}

    jd, tz_err = _local_to_utc_jd(dt, timezone, latitude, longitude)
    if tz_err:
        return {"error": tz_err}

    swe.set_topo(longitude, latitude, 0)

    planets = {}
    for name, pid in PLANETS.items():
        result, _ = swe.calc_ut(jd, pid)
        planets[name] = _longitude_to_sign(result[0])

    houses, ascmc = swe.houses(jd, latitude, longitude, b"P")
    house_cusps = []
    for i, cusp in enumerate(houses[:12], start=1):
        info = _longitude_to_sign(cusp)
        info["house"] = i
        house_cusps.append(info)

    asc = _longitude_to_sign(ascmc[0])
    mc = _longitude_to_sign(ascmc[1])

    return {
        "birth_date": birth_date,
        "birth_time": birth_time,
        "time_unknown": time_unknown or not birth_time,
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone,
        "julian_day": round(jd, 6),
        "planets": planets,
        "houses": house_cusps,
        "ascendant": asc,
        "midheaven": mc,
        "house_system": "Placidus",
    }


def compute_birth_chart_from_params(
    birth_date: str,
    birth_time: str | None,
    latitude: float,
    longitude: float,
    timezone: str,
) -> dict:
    return compute_birth_chart_impl(
        birth_date, birth_time, latitude, longitude, timezone, time_unknown=not birth_time
    )
