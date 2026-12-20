"""Weather tool backed by Open-Meteo (free, no API key required)."""

from __future__ import annotations

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def geocode(location: str) -> dict | None:
    """Resolve a place name to coordinates."""
    response = requests.get(
        GEOCODE_URL,
        params={"name": location, "count": 1, "language": "en", "format": "json"},
        timeout=15,
    )
    response.raise_for_status()
    results = response.json().get("results") or []
    return results[0] if results else None


def get_weather(location: str) -> dict:
    """Current temperature and conditions for a place name."""
    place = geocode(location)
    if not place:
        raise ValueError(f"Could not find location: {location}")
    response = requests.get(
        FORECAST_URL,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,weather_code",
            "timezone": "auto",
        },
        timeout=15,
    )
    response.raise_for_status()
    current = response.json().get("current", {})
    return {
        "location": place.get("name", location),
        "country": place.get("country"),
        "temp_c": current.get("temperature_2m"),
        "feels_like_c": current.get("apparent_temperature"),
        "weather_code": current.get("weather_code"),
    }
