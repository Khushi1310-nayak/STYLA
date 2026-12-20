"""Weather agent.

Phase 1: real current weather from Open-Meteo (free, no API key) when a
location is given; otherwise the temperature passed in is used, which keeps
tests and offline demos deterministic.
"""

from __future__ import annotations

from typing import Any

from styla.agents.base import AgentBase
from styla.tools.weather import get_weather
from styla.utils import weather_suggested_season_tags


class WeatherAgent(AgentBase):
    def run(
        self, location: str | None = None, temp_c: float | None = None, **_: Any
    ) -> dict[str, Any]:
        if location:
            try:
                weather = get_weather(location)
                if weather.get("temp_c") is not None:
                    self.log(
                        f"Open-Meteo weather for {weather['location']}: {weather['temp_c']}C"
                    )
                    return {
                        **weather,
                        "season_tags": weather_suggested_season_tags(weather["temp_c"]),
                        "source": "open-meteo",
                    }
            except Exception as exc:
                self.log(f"Weather API failed ({exc}); falling back to temperature input")

        temp = 22 if temp_c is None else temp_c
        self.log(f"Query weather for {location or 'default'} (mock): {temp}C")
        return {
            "location": location or "default",
            "temp_c": temp,
            "season_tags": weather_suggested_season_tags(temp),
            "source": "mock",
        }
