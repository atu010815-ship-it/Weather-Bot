"""HTTP transport for the explicitly supported OpenWeather endpoints."""

from __future__ import annotations

import os
from typing import Any, Mapping

import requests
from dotenv import load_dotenv

from .exceptions import APIConnectionError, OpenWeatherAPIError


class OpenWeatherTransport:
    """Owns API credentials, timeout handling, and a reusable HTTP session."""

    CURRENT_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
    FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
    AIR_POLLUTION_URL = "https://api.openweathermap.org/data/2.5/air_pollution"
    AIR_POLLUTION_FORECAST_URL = "https://api.openweathermap.org/data/2.5/air_pollution/forecast"
    DIRECT_GEOCODING_URL = "https://api.openweathermap.org/geo/1.0/direct"
    REVERSE_GEOCODING_URL = "https://api.openweathermap.org/geo/1.0/reverse"

    def __init__(self, api_key: str | None = None, timeout: float = 10.0) -> None:
        """Initialize transport with an explicit key or an environment key."""
        load_dotenv()
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY") or os.getenv("API_KEY")
        if not self.api_key:
            raise OpenWeatherAPIError("Не задан API-ключ OpenWeatherMap.")
        if timeout <= 0:
            raise ValueError("timeout должен быть положительным числом.")
        self.timeout = timeout
        self.session = requests.Session()

    def get(self, endpoint: str, params: Mapping[str, Any]) -> Any:
        """Issue a GET request, attach the API key, and return decoded JSON."""
        query = dict(params)
        query["appid"] = self.api_key
        try:
            response = self.session.get(endpoint, params=query, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise APIConnectionError(f"Ошибка соединения с OpenWeatherMap: {exc}") from exc
        except ValueError as exc:
            raise APIConnectionError("OpenWeatherMap вернул некорректный JSON.") from exc
        if isinstance(payload, dict) and payload.get("cod") in ("401", 401):
            raise APIConnectionError("OpenWeatherMap отклонил API-ключ.")
        return payload

    def close(self) -> None:
        """Close the reusable HTTP session."""
        self.session.close()
