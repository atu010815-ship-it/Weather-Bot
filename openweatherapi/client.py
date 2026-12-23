"""Public facade composing transport, geocoding, weather, and air services."""

from datetime import datetime, timedelta, timezone
from typing import Any

from .air_quality import AirQualityService
from .exceptions import APIConnectionError
from .formatters import WeatherFormatter
from .geocoding import GeocodingService
from .transport import OpenWeatherTransport


class OpenWeatherAPI:
    """OOP facade for city and coordinate weather operations."""

    def __init__(self, api_key: str | None = None, timeout: float = 10.0) -> None:
        self._transport = OpenWeatherTransport(api_key, timeout)
        self._geocoding = GeocodingService(self._transport)
        self._air_quality = AirQualityService(self._transport)
        self._formatter = WeatherFormatter()

    def close(self) -> None:
        """Close the shared HTTP session."""
        self._transport.close()

    def __enter__(self) -> "OpenWeatherAPI":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _direct_geocode(self, city: str) -> dict[str, Any]:
        return self._geocoding.direct(city)

    def geocode_city(self, city: str) -> dict[str, Any]:
        """Resolve a city name to location metadata and coordinates."""
        return self._direct_geocode(city)

    def find_cities(self, city: str) -> list[dict[str, Any]]:
        """Find city candidates for a user to disambiguate."""
        return self._geocoding.search(city)

    def get_air_quality_by_city(self, city: str) -> dict[str, Any]:
        """Get current air quality and location metadata for a city."""
        place = self._direct_geocode(city)
        analysis = self._analyze_air_quality(self._air_pollution(float(place["lat"]), float(place["lon"])))
        return {
            "город": place.get("name"),
            "страна": place.get("country"),
            "широта": place["lat"],
            "долгота": place["lon"],
            "качество_воздуха": analysis,
        }

    def _reverse_geocode(self, lat: float, lon: float) -> dict[str, Any] | None:
        return self._geocoding.reverse(lat, lon)

    def _current_weather(self, lat: float, lon: float) -> dict[str, Any]:
        data = self._transport.get(self._transport.CURRENT_WEATHER_URL, {"lat": lat, "lon": lon})
        if not isinstance(data, dict) or not isinstance(data.get("main"), dict) or not isinstance(data.get("weather"), list):
            raise APIConnectionError("Некорректная структура текущей погоды.")
        return data

    def _forecast_weather(self, lat: float, lon: float) -> dict[str, Any]:
        data = self._transport.get(self._transport.FORECAST_URL, {"lat": lat, "lon": lon})
        if not isinstance(data, dict) or not isinstance(data.get("list"), list):
            raise APIConnectionError("Некорректная структура прогноза.")
        return data

    def _air_pollution(self, lat: float, lon: float) -> dict[str, Any]:
        return self._air_quality.fetch(lat, lon)

    def _analyze_air_quality(self, air_data: dict[str, Any]) -> dict[str, Any]:
        return self._air_quality.analyze(air_data)

    def _format_basic_weather(self, data: dict[str, Any]) -> dict[str, Any]:
        return self._formatter.current(data)

    def _format_extended_weather(self, data: dict[str, Any], lat: float, lon: float) -> dict[str, Any]:
        return self._formatter.extended(data, self._air_quality.analyze(self._air_pollution(lat, lon)))

    def _format_forecast_data(self, data: dict[str, Any]) -> dict[str, Any]:
        return self._formatter.forecast(data)

    @staticmethod
    def _validate_coordinates(lat: float, lon: float) -> None:
        if not -90 <= lat <= 90 or not -180 <= lon <= 180:
            raise ValueError("Координаты вне допустимого диапазона.")

    def get_weather_by_city(self, city: str, extended: bool = False) -> dict[str, Any]:
        """Get current weather for a city."""
        place = self._direct_geocode(city)
        lat, lon = float(place["lat"]), float(place["lon"])
        data = self._current_weather(lat, lon)
        result = self._format_extended_weather(data, lat, lon) if extended else self._format_basic_weather(data)
        # The weather endpoint can return the nearest station's settlement name.
        # Keep the location name resolved from the user's original city query.
        if place.get("name"):
            result["город"] = place["name"]
        if place.get("country"):
            result["страна"] = place["country"]
        result["координаты"] = {"широта": lat, "долгота": lon}
        return result

    def get_forecast_by_city(self, city: str, extended: bool = False) -> dict[str, Any]:
        """Get a five-day weather forecast and, optionally, four-day air forecast."""
        place = self._direct_geocode(city)
        lat, lon = float(place["lat"]), float(place["lon"])
        weather_data = self._forecast_weather(lat, lon)
        result = self._format_forecast_data(weather_data)
        if place.get("name"):
            result["город"] = place["name"]
        if place.get("country"):
            result["страна"] = place["country"]
        result["координаты"] = {"широта": lat, "долгота": lon}
        if extended:
            air_forecast = self._air_quality.fetch_forecast(lat, lon).get("list", [])
            offset = int(weather_data.get("city", {}).get("timezone", 0) or 0)
            air_times = [(item.get("dt"), item) for item in air_forecast if isinstance(item, dict) and isinstance(item.get("dt"), (int, float))]
            for entry in result.get("прогноз", []):
                try:
                    local_dt = datetime.strptime(entry["дата_время"], "%Y-%m-%d %H:%M:%S")
                    timestamp = local_dt.replace(tzinfo=timezone(timedelta(seconds=offset))).timestamp()
                except (KeyError, TypeError, ValueError):
                    continue
                if not air_times:
                    break
                air_timestamp, air_item = min(air_times, key=lambda pair: abs(pair[0] - timestamp))
                if abs(air_timestamp - timestamp) <= 90 * 60:
                    analysis = self._analyze_air_quality({"list": [air_item]})
                    entry["качество_воздуха"] = {
                        "aqi_index": analysis["aqi_index"],
                        "aqi_label": analysis["aqi_label"],
                    }
        return result

    def get_forecast_by_coordinates(self, lat: float, lon: float, extended: bool = False) -> dict[str, Any]:
        """Get a five-day weather forecast for selected coordinates."""
        self._validate_coordinates(lat, lon)
        weather_data = self._forecast_weather(lat, lon)
        result = self._format_forecast_data(weather_data)
        location = self._reverse_geocode(lat, lon)
        result["координаты"] = {"широта": lat, "долгота": lon}
        if location:
            result["город"] = location.get("name", result.get("город"))
            result["страна"] = location.get("country", result.get("страна"))
        if extended:
            air_forecast = self._air_quality.fetch_forecast(lat, lon).get("list", [])
            offset = int(weather_data.get("city", {}).get("timezone", 0) or 0)
            air_times = [(item.get("dt"), item) for item in air_forecast if isinstance(item, dict) and isinstance(item.get("dt"), (int, float))]
            for entry in result.get("прогноз", []):
                try:
                    local_dt = datetime.strptime(entry["дата_время"], "%Y-%m-%d %H:%M:%S")
                    timestamp = local_dt.replace(tzinfo=timezone(timedelta(seconds=offset))).timestamp()
                except (KeyError, TypeError, ValueError):
                    continue
                if not air_times:
                    break
                air_timestamp, air_item = min(air_times, key=lambda pair: abs(pair[0] - timestamp))
                if abs(air_timestamp - timestamp) <= 90 * 60:
                    analysis = self._analyze_air_quality({"list": [air_item]})
                    entry["качество_воздуха"] = {
                        "aqi_index": analysis["aqi_index"],
                        "aqi_label": analysis["aqi_label"],
                    }
        return result

    def get_weather_by_coordinates(self, lat: float, lon: float, extended: bool = False) -> dict[str, Any]:
        """Get current weather at coordinates, with reverse-geocoded location."""
        self._validate_coordinates(lat, lon)
        data = self._current_weather(lat, lon)
        result = self._format_extended_weather(data, lat, lon) if extended else self._format_basic_weather(data)
        location = self._reverse_geocode(lat, lon)
        result["координаты"] = {"широта": lat, "долгота": lon}
        if location:
            result["местоположение"] = {key: location.get(key) for key in ("name", "state", "country") if key in location}
            if location.get("name"):
                result["город"] = location["name"]
            if location.get("country"):
                result["страна"] = location["country"]
        return result
