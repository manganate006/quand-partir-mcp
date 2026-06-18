"""
Quand Partir MCP Server — Best travel season data for any destination.
Uses Open-Meteo Historical + Marine + Climate APIs (free, no API key).
"""

import json
import math
import logging
from datetime import datetime
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("quand-partir-mcp")

mcp = FastMCP("quand-partir")

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
MARINE_URL = "https://marine-api.open-meteo.com/v1/marine"
CLIMATE_URL = "https://climate-api.open-meteo.com/v1/climate"
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
UA = "quand-partir-mcp/1.0"


async def _fetch_json(url: str, params: dict) -> dict:
    """Fetch JSON from Open-Meteo APIs."""
    import httpx
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(url, params=params, headers={"user-agent": UA})
        resp.raise_for_status()
        return resp.json()


async def _geocode(query: str) -> dict | None:
    """Geocode a place name to lat/lng using Open-Meteo Geocoding API."""
    data = await _fetch_json(GEOCODE_URL, {"name": query, "count": 1, "language": "en"})
    results = data.get("results")
    if not results:
        return None
    r = results[0]
    return {
        "name": r.get("name"),
        "country": r.get("country"),
        "lat": r["latitude"],
        "lng": r["longitude"],
        "timezone": r.get("timezone"),
        "elevation": r.get("elevation"),
        "coastal": abs(r.get("elevation", 999)) < 50,
    }


def _avg(values: list) -> float:
    filtered = [v for v in values if v is not None]
    return sum(filtered) / len(filtered) if filtered else 0


def _monthly_aggregate(daily: dict, keys: list) -> dict:
    """Aggregate daily data into monthly averages/sums."""
    from collections import defaultdict
    months: dict[int, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for i, date in enumerate(daily["time"]):
        m = int(date[5:7])
        for k in keys:
            v = daily[k][i] if k in daily else None
            if v is not None:
                months[m][k].append(v)
    return months


def _compute_climate(months: dict, sea_months: dict | None, uv_months: dict | None) -> list[dict]:
    """Compute monthly climate summary."""
    result = []
    for m in range(1, 13):
        md = months.get(m, {})
        tmax = _avg(md.get("temperature_2m_max", []))
        tmin = _avg(md.get("temperature_2m_min", []))
        precip_values = md.get("precipitation_sum", [])
        rain_mm = sum(precip_values)
        rain_days = sum(1 for x in precip_values if x >= 1.0)
        sunshine_s = _avg(md.get("sunshine_duration", []))
        daylight_s = _avg(md.get("daylight_duration", []))
        humidity = _avg(md.get("relative_humidity_2m_mean", []))
        wind = _avg(md.get("wind_speed_10m_max", []))

        month_data: dict = {
            "month": m,
            "month_name": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1],
            "temp_min_c": round(tmin, 1),
            "temp_max_c": round(tmax, 1),
            "rain_mm": round(rain_mm),
            "rain_days": rain_days,
            "sunshine_hours": round(sunshine_s / 3600, 1) if sunshine_s else None,
            "daylight_hours": round(daylight_s / 3600, 1) if daylight_s else None,
            "humidity_pct": round(humidity) if humidity else None,
            "wind_max_kmh": round(wind) if wind else None,
        }

        if sea_months and m in sea_months:
            sea_vals = sea_months[m].get("sea_surface_temperature_max", [])
            if sea_vals:
                month_data["sea_temp_c"] = round(_avg(sea_vals), 1)

        if uv_months and m in uv_months:
            uv_vals = uv_months[m].get("uv_index_max", [])
            if uv_vals:
                month_data["uv_index_max"] = round(_avg(uv_vals), 1)

        result.append(month_data)
    return result


def _score_month(m: dict) -> dict:
    """Add a travel score and recommendation."""
    score = 0
    reasons = []

    avg_temp = (m["temp_min_c"] + m["temp_max_c"]) / 2
    if 18 <= avg_temp <= 28:
        score += 3
    elif 15 <= avg_temp <= 30:
        score += 2
    elif 10 <= avg_temp <= 35:
        score += 1
    else:
        reasons.append("extreme temperature")

    if m["rain_days"] <= 5:
        score += 3
    elif m["rain_days"] <= 10:
        score += 2
    elif m["rain_days"] <= 15:
        score += 1
    else:
        reasons.append("rainy")

    sun = m.get("sunshine_hours")
    if sun and sun >= 10:
        score += 2
    elif sun and sun >= 7:
        score += 1

    sea = m.get("sea_temp_c")
    if sea:
        if sea >= 24:
            score += 2
        elif sea >= 20:
            score += 1

    hum = m.get("humidity_pct")
    if hum and hum > 80:
        score -= 1
        reasons.append("humid")

    m["score"] = min(score, 10)
    if score >= 8:
        m["verdict"] = "excellent"
    elif score >= 6:
        m["verdict"] = "good"
    elif score >= 4:
        m["verdict"] = "fair"
    else:
        m["verdict"] = "avoid"
    if reasons:
        m["warnings"] = reasons
    return m


@mcp.tool()
async def when_to_go(
    destination: str,
    years: str = "2022,2023,2024",
) -> str:
    """
    Get monthly climate data for a destination to determine the best time to visit.
    Returns temperature, rain, sunshine, daylight, humidity, wind, sea temperature, UV index, and a travel score for each month.

    Args:
        destination: Place name (e.g. "Bali", "Sardinia", "Tenerife", "Nice France")
        years: Comma-separated years to average over (default: 2022,2023,2024)
    """
    geo = await _geocode(destination)
    if not geo:
        return json.dumps({"error": f"Could not find location: {destination}"})

    lat, lng = geo["lat"], geo["lng"]
    year_list = [int(y.strip()) for y in years.split(",")]
    logger.info(f"Climate for {geo['name']}, {geo['country']} ({lat}, {lng}) over {year_list}")

    all_daily_keys = [
        "temperature_2m_max", "temperature_2m_min", "precipitation_sum",
        "sunshine_duration", "daylight_duration", "wind_speed_10m_max",
    ]
    from collections import defaultdict
    combined_months: dict[int, dict[str, list]] = defaultdict(lambda: defaultdict(list))

    for year in year_list:
        try:
            data = await _fetch_json(ARCHIVE_URL, {
                "latitude": lat, "longitude": lng,
                "start_date": f"{year}-01-01", "end_date": f"{year}-12-31",
                "daily": ",".join(all_daily_keys),
                "timezone": "auto",
            })
            months = _monthly_aggregate(data["daily"], all_daily_keys)
            for m in range(1, 13):
                for k in all_daily_keys:
                    combined_months[m][k].extend(months.get(m, {}).get(k, []))
        except Exception as e:
            logger.warning(f"Failed to fetch {year}: {e}")

    for year in year_list:
        try:
            data = await _fetch_json(ARCHIVE_URL, {
                "latitude": lat, "longitude": lng,
                "start_date": f"{year}-01-01", "end_date": f"{year}-12-31",
                "daily": "precipitation_sum",
                "hourly": "relative_humidity_2m",
                "timezone": "auto",
            })
            if "hourly" in data and "relative_humidity_2m" in data["hourly"]:
                hourly_times = data["hourly"]["time"]
                hourly_rh = data["hourly"]["relative_humidity_2m"]
                daily_rh: dict[str, list] = defaultdict(list)
                for i, t in enumerate(hourly_times):
                    day = t[:10]
                    if hourly_rh[i] is not None:
                        daily_rh[day].append(hourly_rh[i])
                for day, vals in daily_rh.items():
                    m = int(day[5:7])
                    combined_months[m]["relative_humidity_2m_mean"].append(_avg(vals))
        except Exception as e:
            logger.warning(f"Failed to fetch humidity {year}: {e}")

    sea_months = None
    try:
        sea_daily: dict[int, dict[str, list]] = defaultdict(lambda: defaultdict(list))
        for year in year_list:
            data = await _fetch_json(MARINE_URL, {
                "latitude": lat, "longitude": lng,
                "start_date": f"{year}-01-01", "end_date": f"{year}-12-31",
                "daily": "sea_surface_temperature_max",
                "timezone": "auto",
            })
            if "daily" in data and data["daily"].get("sea_surface_temperature_max"):
                months = _monthly_aggregate(data["daily"], ["sea_surface_temperature_max"])
                for m in range(1, 13):
                    sea_daily[m]["sea_surface_temperature_max"].extend(
                        months.get(m, {}).get("sea_surface_temperature_max", [])
                    )
        if any(sea_daily[m].get("sea_surface_temperature_max") for m in range(1, 13)):
            sea_months = sea_daily
    except Exception as e:
        logger.info(f"No sea temp data (inland location): {e}")

    uv_months = None
    try:
        data = await _fetch_json(CLIMATE_URL, {
            "latitude": lat, "longitude": lng,
            "daily": "uv_index_max",
            "models": "EC_Earth3P_HR",
            "start_date": f"{year_list[-1]}-01-01",
            "end_date": f"{year_list[-1]}-12-31",
        })
        if "daily" in data:
            uv_months = _monthly_aggregate(data["daily"], ["uv_index_max"])
    except Exception as e:
        logger.info(f"No UV data: {e}")

    climate = _compute_climate(combined_months, sea_months, uv_months)
    climate = [_score_month(m) for m in climate]

    best = sorted(climate, key=lambda x: x["score"], reverse=True)
    best_months = [m["month_name"] for m in best if m["score"] >= 6]

    return json.dumps({
        "destination": geo["name"],
        "country": geo["country"],
        "coordinates": {"lat": lat, "lng": lng},
        "elevation_m": geo.get("elevation"),
        "has_sea_data": sea_months is not None,
        "years_averaged": year_list,
        "best_months": best_months,
        "climate": climate,
    }, ensure_ascii=False, indent=2)


@mcp.tool()
async def compare_destinations(
    destinations: str,
    month: int,
    years: str = "2022,2023,2024",
) -> str:
    """
    Compare climate data for multiple destinations for a specific month.
    Helps decide which destination is best for a given travel period.

    Args:
        destinations: Comma-separated place names (e.g. "Sardinia, Tenerife, Algarve")
        month: Month number (1-12)
        years: Comma-separated years to average over
    """
    dest_list = [d.strip() for d in destinations.split(",") if d.strip()]
    results = []

    for dest in dest_list:
        raw = await when_to_go(dest, years)
        data = json.loads(raw)
        if "error" in data:
            results.append({"destination": dest, "error": data["error"]})
            continue

        month_data = next((m for m in data["climate"] if m["month"] == month), None)
        if month_data:
            results.append({
                "destination": data["destination"],
                "country": data["country"],
                **month_data,
            })

    results.sort(key=lambda x: x.get("score", 0), reverse=True)

    month_name = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][month - 1]
    return json.dumps({
        "month": month,
        "month_name": month_name,
        "comparison": results,
    }, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
