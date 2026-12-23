"""Async bridge between VKBottle and the synchronous OpenWeather client."""

import asyncio
import threading
from typing import Any

from openweatherapi import OpenWeatherAPI


class WeatherService:
    """Run blocking OpenWeather requests outside VKBottle's event loop."""

    def __init__(self, client: OpenWeatherAPI | None = None) -> None:
        self.client = client or OpenWeatherAPI()
        self._lock = threading.Lock()

    def _call(self, method: Any, *args: Any, **kwargs: Any) -> Any:
        with self._lock:
            return method(*args, **kwargs)

    async def current(self, city: str, extended: bool = False) -> dict[str, Any]:
        return await asyncio.to_thread(self._call, self.client.get_weather_by_city, city, extended)

    async def find_cities(self, city: str) -> list[dict[str, Any]]:
        return await asyncio.to_thread(self._call, self.client.find_cities, city)

    async def forecast(self, city: str, extended: bool = False) -> dict[str, Any]:
        return await asyncio.to_thread(self._call, self.client.get_forecast_by_city, city, extended)

    async def forecast_by_coordinates(self, lat: float, lon: float, extended: bool = False) -> dict[str, Any]:
        return await asyncio.to_thread(self._call, self.client.get_forecast_by_coordinates, lat, lon, extended)

    async def by_coordinates(self, lat: float, lon: float, extended: bool = False) -> dict[str, Any]:
        result = await asyncio.to_thread(self._call, self.client.get_weather_by_coordinates, lat, lon, extended)
        result["введенные_координаты"] = {"широта": lat, "долгота": lon}
        return result

