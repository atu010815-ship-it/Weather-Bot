"""Geocoding services backed by OpenWeatherMap's 1.0 endpoints."""

from typing import Any

from .exceptions import APIConnectionError, CityNotFoundError
from .transport import OpenWeatherTransport


class GeocodingService:
    """Resolve city names and coordinates into location metadata."""

    def __init__(self, transport: OpenWeatherTransport) -> None:
        self._transport = transport

    @staticmethod
    def _russian_name(place: dict[str, Any], fallback: str = "") -> dict[str, Any]:
        """Prefer OpenWeather's Russian localized place name when available."""
        local_names = place.get("local_names")
        russian_name = local_names.get("ru") if isinstance(local_names, dict) else None
        if isinstance(russian_name, str) and russian_name.strip():
            return {**place, "name": russian_name.strip()}
        if fallback and any("А" <= char <= "я" or char in "Ёё" for char in fallback):
            return {**place, "name": fallback.strip()}
        return place

    def direct(self, city: str) -> dict[str, Any]:
        """Return the first direct-geocoding result for a city query."""
        if not city or not city.strip():
            raise ValueError("Название города не должно быть пустым.")
        result = self._transport.get(self._transport.DIRECT_GEOCODING_URL, {"q": city.strip(), "limit": 1})
        if not isinstance(result, list) or not result:
            raise CityNotFoundError(f"Город «{city}» не найден.")
        place = result[0]
        if not isinstance(place, dict) or not isinstance(place.get("lat"), (int, float)) or not isinstance(place.get("lon"), (int, float)):
            raise APIConnectionError("Некорректная структура ответа геокодирования.")
        return self._russian_name(place, city)

    def search(self, city: str, limit: int = 5) -> list[dict[str, Any]]:
        """Return distinct city candidates for user disambiguation."""
        if not city or not city.strip():
            raise ValueError("Название города не должно быть пустым.")
        result = self._transport.get(
            self._transport.DIRECT_GEOCODING_URL,
            {"q": city.strip(), "limit": max(1, min(limit, 5))},
        )
        if not isinstance(result, list):
            raise APIConnectionError("Некорректная структура ответа геокодирования.")
        candidates: list[dict[str, Any]] = []
        seen: set[tuple[float, float]] = set()
        for place in result:
            if not isinstance(place, dict) or not isinstance(place.get("lat"), (int, float)) or not isinstance(place.get("lon"), (int, float)):
                continue
            coords = (round(float(place["lat"]), 4), round(float(place["lon"]), 4))
            if coords in seen:
                continue
            seen.add(coords)
            candidates.append(self._russian_name(place, city))
        if not candidates:
            raise CityNotFoundError(f"Город «{city}» не найден.")
        return candidates

    def reverse(self, lat: float, lon: float) -> dict[str, Any] | None:
        """Return the first reverse-geocoding result, if present."""
        result = self._transport.get(self._transport.REVERSE_GEOCODING_URL, {"lat": lat, "lon": lon, "limit": 1})
        if not isinstance(result, list):
            raise APIConnectionError("Некорректная структура обратного геокодирования.")
        return self._russian_name(result[0]) if result and isinstance(result[0], dict) else None
