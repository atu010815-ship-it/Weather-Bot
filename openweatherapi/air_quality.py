"""Air pollution retrieval and pollutant band analysis."""

from typing import Any, Mapping

from .exceptions import APIConnectionError
from .transport import OpenWeatherTransport


class AirQualityService:
    """Fetch air pollution data and describe AQI and pollutant levels."""

    _BANDS = {
        "so2": ((20, 80, 250, 350), "SO₂"), "no2": ((40, 70, 150, 200), "NO₂"),
        "pm10": ((20, 50, 100, 200), "PM10"), "pm2_5": ((10, 25, 50, 75), "PM2.5"),
        "o3": ((60, 100, 140, 180), "O₃"), "co": ((4400, 9400, 12400, 15400), "CO"),
    }
    _LABELS = ("Хорошее", "Удовлетворительное", "Умеренное", "Плохое", "Очень плохое")
    _SUMMARIES = {
        1: "Качество воздуха хорошее. Основные загрязнители находятся в безопасном диапазоне.",
        2: "Качество воздуха удовлетворительное.",
        3: "Качество воздуха умеренное. Некоторые загрязнители выше идеальных значений.",
        4: "Качество воздуха плохое. Чувствительным группам следует сократить время на улице.",
        5: "Качество воздуха очень плохое. Риск для здоровья высокий.",
    }

    def __init__(self, transport: OpenWeatherTransport) -> None:
        self._transport = transport

    def fetch(self, lat: float, lon: float) -> dict[str, Any]:
        """Fetch a validated air pollution response."""
        data = self._transport.get(self._transport.AIR_POLLUTION_URL, {"lat": lat, "lon": lon})
        if not isinstance(data, dict) or not isinstance(data.get("list"), list) or not data["list"]:
            raise APIConnectionError("Некорректная структура данных о загрязнении воздуха.")
        return data

    def fetch_forecast(self, lat: float, lon: float) -> dict[str, Any]:
        """Fetch the hourly air pollution forecast (available up to four days)."""
        data = self._transport.get(
            self._transport.AIR_POLLUTION_FORECAST_URL,
            {"lat": lat, "lon": lon},
        )
        if not isinstance(data, dict) or not isinstance(data.get("list"), list):
            raise APIConnectionError("Некорректная структура прогноза качества воздуха.")
        return data

    def analyze(self, air_data: Mapping[str, Any]) -> dict[str, Any]:
        """Return AQI, per-pollutant bands, and a Russian human summary."""
        try:
            item = air_data["list"][0]
            aqi = int(item["main"]["aqi"])
            components = item["components"]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise APIConnectionError("Некорректные данные для анализа качества воздуха.") from exc
        if not isinstance(components, Mapping) or not 1 <= aqi <= 5:
            raise APIConnectionError("Некорректные данные для анализа качества воздуха.")
        details: dict[str, dict[str, Any]] = {}
        elevated: list[str] = []
        for key, (limits, pollutant) in self._BANDS.items():
            value = components.get(key)
            if not isinstance(value, (int, float)):
                raise APIConnectionError(f"В ответе отсутствует корректное значение {key}.")
            level = next((index for index, threshold in enumerate(limits) if value < threshold), 4)
            details[key] = {"название": pollutant, "значение": value, "уровень": self._LABELS[level]}
            if level > 0:
                elevated.append(pollutant)
        summary = self._SUMMARIES[aqi]
        if elevated:
            summary += " Повышены: " + ", ".join(elevated) + "."
        return {"aqi_index": aqi, "aqi_label": self._LABELS[aqi - 1], "pollutant_details": details, "human_summary": summary}
