"""Response formatting for documented weather JSON fields."""

from datetime import datetime, timedelta, timezone
from typing import Any, Mapping


class WeatherFormatter:
    """Convert API responses to a stable, Russian-keyed application shape."""

    @staticmethod
    def current(data: Mapping[str, Any]) -> dict[str, Any]:
        main = data["main"]
        weather = data["weather"][0] if data["weather"] else {}
        return {
            "город": data.get("name"), "страна": data.get("sys", {}).get("country"),
            "описание": weather.get("description"),
            "температура_c": round(float(main["temp"]) - 273.15, 2),
            "ощущается_c": round(float(main["feels_like"]) - 273.15, 2) if "feels_like" in main else None,
            "влажность": main.get("humidity"), "ветер_м_с": data.get("wind", {}).get("speed"),
            "облачность_проц": data.get("clouds", {}).get("all"),
        }

    @classmethod
    def extended(cls, data: Mapping[str, Any], air_analysis: dict[str, Any]) -> dict[str, Any]:
        main, sys_data = data["main"], data.get("sys", {})
        result = cls.current(data)
        timezone_offset = int(data.get("timezone", 0) or 0)

        def local_time(timestamp: Any) -> str | None:
            if not isinstance(timestamp, (int, float)):
                return None
            utc_time = datetime.fromtimestamp(timestamp, tz=timezone.utc)
            return (utc_time + timedelta(seconds=timezone_offset)).strftime("%H:%M")

        result.update({
            "давление_гпа": main.get("pressure"), "уровень_моря_гпа": main.get("sea_level"),
            "уровень_земли_гпа": main.get("grnd_level"), "видимость_м": data.get("visibility"),
            "восход": local_time(sys_data.get("sunrise")), "закат": local_time(sys_data.get("sunset")),
            "анализ_качества_воздуха": air_analysis,
        })
        return result

    @staticmethod
    def forecast(data: Mapping[str, Any]) -> dict[str, Any]:
        entries = []
        for item in data["list"]:
            main, weather = item.get("main", {}), item.get("weather", [{}])
            entries.append({
                "дата_время": item.get("dt_txt"),
                "температура_c": round(float(main["temp"]) - 273.15, 2) if "temp" in main else None,
                "влажность": main.get("humidity"), "давление_гпа": main.get("pressure"),
                "описание": weather[0].get("description") if weather else None,
                "облачность_проц": item.get("clouds", {}).get("all"),
                "ветер_м_с": item.get("wind", {}).get("speed"), "вероятность_осадков": item.get("pop"),
            })
        return {"город": data.get("city", {}).get("name"), "страна": data.get("city", {}).get("country"), "прогноз": entries}
