"""Backward-compatible import entry point for the modular client package."""

from collections import defaultdict
from datetime import datetime

from openweatherapi import APIConnectionError, CityNotFoundError, OpenWeatherAPI, OpenWeatherAPIError

__all__ = ["OpenWeatherAPI", "OpenWeatherAPIError", "CityNotFoundError", "APIConnectionError"]


def get_city_report(weather_api: OpenWeatherAPI, city: str) -> dict:
    """Collect all supported information for one city in a single report."""
    location = weather_api.geocode_city(city)
    current = weather_api.get_weather_by_city(city, extended=True)
    forecast = weather_api.get_forecast_by_city(city, extended=True)
    air_analysis = current.get("анализ_качества_воздуха", {})
    if isinstance(air_analysis, dict) and air_analysis.get("human_summary"):
        current["резюме_качества_воздуха"] = air_analysis["human_summary"]
    return {
        "геокодинг": location,
        "текущая_погода": current,
        "прогноз_на_5_дней": forecast,
    }


def get_current_report(weather_api: OpenWeatherAPI, city: str) -> dict:
    """Collect location, current weather, and concise air quality for a city."""
    location = weather_api.geocode_city(city)
    current = weather_api.get_weather_by_city(city, extended=True)
    air_analysis = current.get("анализ_качества_воздуха", {})
    if isinstance(air_analysis, dict) and air_analysis.get("human_summary"):
        current["резюме_качества_воздуха"] = air_analysis["human_summary"]
    return {"геокодинг": location, "текущая_погода": current}


def print_city_report(city: str, report: dict) -> None:
    """Print one city report as readable text instead of raw JSON."""
    labels = {
        "геокодинг": "Местоположение",
        "текущая_погода": "Текущая погода",
        "прогноз_на_5_дней": "Прогноз на 5 дней",
        "качество_воздуха": "Качество воздуха",
        "город": "Город",
        "страна": "Страна",
        "широта": "Широта",
        "долгота": "Долгота",
        "name": "Название",
        "state": "Регион",
        "country": "Страна",
        "lat": "Широта",
        "lon": "Долгота",
        "aqi_index": "Индекс AQI",
        "aqi_label": "Оценка AQI",
        "human_summary": "Описание",
        "pollutant_details": "Загрязнители",
        "прогноз": "Прогноз по времени",
        "дата_время": "Дата и время",
        "температура_c": "Температура, °C",
        "давление_гпа": "Давление, гПа",
        "ощущается_c": "Ощущается как, °C",
        "восход": "Восход",
        "закат": "Закат",
        "резюме_качества_воздуха": "Качество воздуха",
        "влажность": "Влажность, %",
        "ветер_м_с": "Ветер, м/с",
        "облачность_проц": "Облачность, %",
        "описание": "Погодные условия",
        "вероятность_осадков": "Вероятность осадков",
        "значение": "Значение",
        "уровень": "Уровень",
    }

    print(f"\n{'=' * 60}\n{city}\n{'=' * 60}")
    for section, value in report.items():
        print(f"\n{labels.get(section, section.replace('_', ' ').capitalize())}:")
        if section == "геокодинг" and isinstance(value, dict):
            value = {key: value[key] for key in ("name", "state", "country", "lat", "lon") if key in value}
        if section == "прогноз_на_5_дней" and isinstance(value, dict):
            print_forecast(value)
            continue
        print_readable_value(value, labels, indent=2)


def print_forecast(forecast: dict) -> None:
    """Group the three-hour forecast into readable daily sections."""
    entries = forecast.get("прогноз", [])
    by_day: dict[str, list[dict]] = defaultdict(list)
    for entry in entries:
        timestamp = str(entry.get("дата_время", ""))
        by_day[timestamp[:10]].append(entry)

    month_names = ("января", "февраля", "марта", "апреля", "мая", "июня",
                   "июля", "августа", "сентября", "октября", "ноября", "декабря")
    conditions = {
        "clear sky": "ясно", "few clouds": "малооблачно", "scattered clouds": "переменная облачность",
        "broken clouds": "облачно с прояснениями", "overcast clouds": "пасмурно",
        "light rain": "небольшой дождь", "moderate rain": "умеренный дождь", "heavy intensity rain": "сильный дождь",
        "light snow": "небольшой снег", "snow": "снег", "mist": "дымка", "fog": "туман",
        "drizzle": "морось",
    }

    for day, day_entries in by_day.items():
        try:
            parsed_day = datetime.strptime(day, "%Y-%m-%d")
            heading = f"{parsed_day.day} {month_names[parsed_day.month - 1]}"
        except ValueError:
            heading = day
        print(f"  {heading}:")
        for entry in day_entries:
            timestamp = str(entry.get("дата_время", ""))
            time = timestamp[11:16] if len(timestamp) >= 16 else "--:--"
            temperature = entry.get("температура_c")
            temp_text = f"{temperature:+.1f} °C" if isinstance(temperature, (int, float)) else "нет данных"
            description = str(entry.get("описание", "нет описания")).lower()
            description = conditions.get(description, description)
            wind = entry.get("ветер_м_с")
            wind_text = f"{wind:.1f} м/с" if isinstance(wind, (int, float)) else "нет данных"
            rain = entry.get("вероятность_осадков")
            rain_text = f"{round(rain * 100)}%" if isinstance(rain, (int, float)) else "нет данных"
            humidity = entry.get("влажность")
            humidity_text = f"{humidity}%" if humidity is not None else "нет данных"
            air = entry.get("качество_воздуха")
            if isinstance(air, dict):
                air_text = f"AQI {air.get('aqi_index')} — {air.get('aqi_label')}"
            else:
                air_text = "прогноз AQI недоступен"
            print(f"    {time}  {temp_text} | {description} | ветер {wind_text} | влажность {humidity_text} | осадки {rain_text} | воздух: {air_text}")


def print_readable_value(value: object, labels: dict[str, str], indent: int = 0) -> None:
    """Print nested report data with readable labels and compact forecast rows."""
    prefix = " " * indent
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"pollutant_details", "анализ_качества_воздуха"}:
                continue
            if key == "резюме_качества_воздуха":
                print(f"{prefix}{item}")
                continue
            label = labels.get(str(key), str(key).replace("_", " ").capitalize())
            if isinstance(item, (dict, list)):
                print(f"{prefix}{label}:")
                print_readable_value(item, labels, indent + 2)
            else:
                print(f"{prefix}{label}: {item}")
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                date = item.get("дата_время", "")
                details = [f"{labels.get(str(key), str(key))}: {val}" for key, val in item.items() if key != "дата_время"]
                print(f"{prefix}- {date}: " + "; ".join(details))
            else:
                print(f"{prefix}- {item}")
    else:
        print(f"{prefix}{value}")


def main() -> None:
    """Run the interactive full-city report and comparison menu."""
    print("OpenWeather — данные о городах")
    try:
        with OpenWeatherAPI() as weather_api:
            while True:
                print("\n1. Текущий прогноз погоды")
                print("2. Прогноз погоды на 5 дней")
                print("3. Сравнить погоду между двумя локациями")
                print("4. Погода по координатам")
                print("0. Выход")
                choice = input("Выберите действие: ").strip()
                if choice == "0":
                    break

                try:
                    if choice == "1":
                        city = input("Город: ").strip()
                        result = {city: get_current_report(weather_api, city)}
                    elif choice == "2":
                        city = input("Город: ").strip()
                        report = get_city_report(weather_api, city)
                        result = {city: {
                            "геокодинг": report["геокодинг"],
                            "прогноз_на_5_дней": report["прогноз_на_5_дней"],
                        }}
                    elif choice == "3":
                        city_a = input("Первый город: ").strip()
                        city_b = input("Второй город: ").strip()
                        result = {
                            city_a: get_current_report(weather_api, city_a),
                            city_b: get_current_report(weather_api, city_b),
                        }
                    elif choice == "4":
                        lat = float(input("Широта (-90…90): ").strip().replace(",", "."))
                        lon = float(input("Долгота (-180…180): ").strip().replace(",", "."))
                        current = weather_api.get_weather_by_coordinates(lat, lon, extended=True)
                        location = current.pop("местоположение", {"lat": lat, "lon": lon})
                        if location.get("name"):
                            current["город"] = location["name"]
                        if location.get("country"):
                            current["страна"] = location["country"]
                        air_analysis = current.get("анализ_качества_воздуха", {})
                        if isinstance(air_analysis, dict) and air_analysis.get("human_summary"):
                            current["резюме_качества_воздуха"] = air_analysis["human_summary"]
                        city = location.get("name") or f"Координаты {lat}, {lon}"
                        print_city_report(city, {"геокодинг": location, "текущая_погода": current})
                        continue
                    else:
                        print("Выберите пункт меню от 0 до 4.")
                        continue
                    for city, report in result.items():
                        print_city_report(city, report)
                except (OpenWeatherAPIError, ValueError) as exc:
                    print(f"Не удалось выполнить запрос: {exc}")
    except OpenWeatherAPIError as exc:
        print(f"Не удалось запустить клиент: {exc}")


if __name__ == "__main__":
    main()
