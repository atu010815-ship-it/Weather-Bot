"""Human-readable VK message formatting, separate from API calls."""

from datetime import datetime
from typing import Any


MONTHS_GENITIVE = (
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
)

WEATHER_DESCRIPTIONS = {
    "clear sky": "ясно",
    "few clouds": "малооблачно",
    "scattered clouds": "переменная облачность",
    "broken clouds": "облачно с прояснениями",
    "overcast clouds": "пасмурно",
    "shower rain": "ливень",
    "light intensity shower rain": "небольшой ливень",
    "heavy intensity shower rain": "сильный ливень",
    "light rain": "небольшой дождь",
    "moderate rain": "умеренный дождь",
    "heavy intensity rain": "сильный дождь",
    "very heavy rain": "очень сильный дождь",
    "extreme rain": "чрезвычайно сильный дождь",
    "freezing rain": "ледяной дождь",
    "light intensity drizzle": "слабая морось",
    "drizzle": "морось",
    "heavy intensity drizzle": "сильная морось",
    "light intensity drizzle rain": "слабая морось с дождём",
    "drizzle rain": "морось с дождём",
    "heavy intensity drizzle rain": "сильная морось с дождём",
    "shower rain and drizzle": "ливень и морось",
    "heavy shower rain and drizzle": "сильный ливень и морось",
    "shower drizzle": "ливневая морось",
    "light snow": "небольшой снег",
    "snow": "снег",
    "heavy snow": "сильный снегопад",
    "sleet": "дождь со снегом",
    "light shower sleet": "небольшой дождь со снегом",
    "shower sleet": "дождь со снегом",
    "light rain and snow": "небольшой дождь со снегом",
    "rain and snow": "дождь со снегом",
    "light shower snow": "небольшой снежный заряд",
    "shower snow": "снежный заряд",
    "heavy shower snow": "сильный снежный заряд",
    "mist": "дымка",
    "smoke": "дым",
    "haze": "мгла",
    "sand/dust whirls": "песчаная или пылевая буря",
    "fog": "туман",
    "sand": "песчаная буря",
    "dust": "пыльная буря",
    "volcanic ash": "вулканический пепел",
    "squalls": "шквал",
    "tornado": "торнадо",
    "thunderstorm": "гроза",
    "thunderstorm with light rain": "гроза с небольшим дождём",
    "thunderstorm with rain": "гроза с дождём",
    "thunderstorm with heavy rain": "гроза с сильным дождём",
    "light thunderstorm": "слабая гроза",
    "heavy thunderstorm": "сильная гроза",
    "ragged thunderstorm": "местами гроза",
    "thunderstorm with light drizzle": "гроза со слабой моросью",
    "thunderstorm with drizzle": "гроза с моросью",
    "thunderstorm with heavy drizzle": "гроза с сильной моросью",
}

COUNTRY_NAMES_RU = {
    "AE": "Объединённые Арабские Эмираты", "AL": "Албания", "AM": "Армения", "AR": "Аргентина",
    "AT": "Австрия", "AU": "Австралия", "AZ": "Азербайджан", "BA": "Босния и Герцеговина",
    "BE": "Бельгия", "BG": "Болгария", "BY": "Беларусь", "BR": "Бразилия", "CA": "Канада",
    "CH": "Швейцария", "CL": "Чили", "CN": "Китай", "CY": "Кипр", "CZ": "Чехия",
    "DE": "Германия", "DK": "Дания", "EE": "Эстония", "EG": "Египет", "ES": "Испания",
    "FI": "Финляндия", "FR": "Франция", "GB": "Великобритания", "GE": "Грузия", "GR": "Греция",
    "HR": "Хорватия", "HU": "Венгрия", "ID": "Индонезия", "IE": "Ирландия", "IL": "Израиль",
    "IN": "Индия", "IQ": "Ирак", "IR": "Иран", "IS": "Исландия", "IT": "Италия", "JP": "Япония",
    "KZ": "Казахстан", "KR": "Южная Корея", "LT": "Литва", "LU": "Люксембург", "LV": "Латвия",
    "MD": "Молдова", "ME": "Черногория", "MK": "Северная Македония", "MX": "Мексика", "MY": "Малайзия",
    "NL": "Нидерланды", "NO": "Норвегия", "NZ": "Новая Зеландия", "PH": "Филиппины", "PL": "Польша",
    "PT": "Португалия", "RO": "Румыния", "RS": "Сербия", "RU": "Россия", "SA": "Саудовская Аравия",
    "SE": "Швеция", "SG": "Сингапур", "SI": "Словения", "SK": "Словакия", "TH": "Таиланд",
    "TR": "Турция", "UA": "Украина", "US": "США", "UZ": "Узбекистан", "VN": "Вьетнам", "ZA": "ЮАР",
}


def russian_country_name(value: Any) -> str:
    country = str(value or "").strip()
    return COUNTRY_NAMES_RU.get(country.upper(), country)


def russian_weather_description(value: Any) -> str:
    """Translate the standard OpenWeather condition descriptions."""
    description = str(value or "—").strip()
    return WEATHER_DESCRIPTIONS.get(description.lower(), description)


def russian_forecast_date(value: str) -> str:
    """Format an OpenWeather timestamp as '27 декабря 2026 г.'."""
    try:
        parsed = datetime.strptime(value[:10], "%Y-%m-%d")
    except (TypeError, ValueError):
        return value
    return f"{parsed.day} {MONTHS_GENITIVE[parsed.month - 1]} {parsed.year} г."


class WeatherFormatter:
    """Format the OpenWeather backend dictionaries for VK messages."""

    @staticmethod
    def current(data: dict[str, Any], extended: bool = False) -> str:
        country = russian_country_name(data.get("страна"))
        city_line = f"🌍 Город: {data.get('город', 'не определён')}"
        if country:
            city_line += f", {country}"
        lines = [
            city_line,
            f"🌡 Температура: {data.get('температура_c', '—')} °C",
            f"🤔 Ощущается как: {data.get('ощущается_c', '—')} °C",
            f"☁️ Условия: {russian_weather_description(data.get('описание'))}",
            f"💧 Влажность: {data.get('влажность', '—')}%",
            f"💨 Ветер: {data.get('ветер_м_с', '—')} м/с",
        ]
        coordinates = data.get("введенные_координаты") or data.get("координаты")
        if isinstance(coordinates, dict):
            lines.append(f"📍 Координаты: {coordinates.get('широта')}, {coordinates.get('долгота')}")
        location = data.get("местоположение")
        if isinstance(location, dict) and location.get("name"):
            lines.append(f"📍 Ближайшее место: {location['name']}")
        if extended:
            if data.get("восход"):
                lines.append(f"🌅 Восход: {data['восход']}")
            if data.get("закат"):
                lines.append(f"🌇 Закат: {data['закат']}")
            analysis = data.get("анализ_качества_воздуха", {})
            if isinstance(analysis, dict):
                if analysis.get("aqi_label"):
                    air_line = (
                        f"🌫 Качество воздуха: AQI {analysis.get('aqi_index', '—')} — {analysis['aqi_label']}"
                    )
                    summary = str(analysis.get("human_summary", "")).strip()
                    if ". " in summary:
                        extra_summary = summary.split(". ", 1)[1].rstrip(".")
                        if extra_summary:
                            air_line += f"; {extra_summary}"
                    lines.append(air_line)
                details = analysis.get("pollutant_details", {})
                elevated = [
                    f"{item.get('название')}: {item.get('уровень')}"
                    for item in details.values()
                    if isinstance(item, dict) and item.get("уровень") not in {"Хорошее", "Удовлетворительное"}
                ]
                if elevated:
                    lines.append("📊 Загрязнители: " + ", ".join(elevated))
        return "\n".join(lines)

    @staticmethod
    def forecast(data: dict[str, Any]) -> str:
        city = data.get("город", "город")
        country = russian_country_name(data.get("страна"))
        title = f"{city}, {country}" if country else str(city)
        lines = [f"📅 Прогноз на 5 дней — {title}"]
        coordinates = data.get("координаты")
        if isinstance(coordinates, dict):
            lines.append(f"📍 Координаты: {coordinates.get('широта')}, {coordinates.get('долгота')}")
        entries = data.get("прогноз", [])
        current_day = None
        for item in entries:
            timestamp = str(item.get("дата_время", ""))
            day = timestamp[:10]
            if day != current_day:
                lines.append(f"\n🗓 {russian_forecast_date(day)}")
                current_day = day
            time = timestamp[11:16] if len(timestamp) >= 16 else "--:--"
            description = russian_weather_description(item.get("описание"))
            rain = item.get("вероятность_осадков")
            rain_text = f" · осадки {round(rain * 100)}%" if isinstance(rain, (int, float)) else ""
            air = item.get("качество_воздуха")
            air_text = (
                f" · качество воздуха: индекс AQI {air.get('aqi_index')} ({air.get('aqi_label')})"
                if isinstance(air, dict)
                else ""
            )
            lines.append(
                f"{time} · {item.get('температура_c', '—')} °C · {description}"
                f" · ветер {item.get('ветер_м_с', '—')} м/с{rain_text}{air_text}"
            )
        if not entries:
            lines.append("Прогноз пока недоступен.")
        return "\n".join(lines)

    @staticmethod
    def forecast_today(data: dict[str, Any]) -> str:
        """Format only the forecast entries whose date is today."""
        today = datetime.now().date().isoformat()
        entries = data.get("прогноз", [])
        today_entries = [
            item for item in entries
            if isinstance(item, dict) and str(item.get("дата_время", "")).startswith(today)
        ]
        if not today_entries:
            city = data.get("город", "город")
            return f"📅 Прогноз на сегодня — {city}\nДля этого города прогноз на сегодня недоступен."
        return WeatherFormatter.forecast({**data, "прогноз": today_entries}).replace("Прогноз на 5 дней", "Прогноз на сегодня", 1)

    @staticmethod
    def comparison(first: dict[str, Any], second: dict[str, Any]) -> str:
        """Format two current weather reports and their temperature difference."""
        first_city = str(first.get("город", "Первый город"))
        second_city = str(second.get("город", "Второй город"))
        first_temp, second_temp = first.get("температура_c"), second.get("температура_c")
        lines = ["⚖️ Сравнение погоды"]
        for data in (first, second):
            name = data.get("город", "Город")
            country = russian_country_name(data.get("страна"))
            title = f"{name}, {country}" if country else str(name)
            lines.extend([
                f"\n🌍 {title}",
                f"🌡 Температура: {data.get('температура_c', '—')} °C",
                f"☁️ Условия: {russian_weather_description(data.get('описание'))}",
                f"💨 Ветер: {data.get('ветер_м_с', '—')} м/с",
            ])
            coordinates = data.get("введенные_координаты") or data.get("координаты")
            if isinstance(coordinates, dict):
                lines.append(f"📍 Координаты: {coordinates.get('широта')}, {coordinates.get('долгота')}")
            air = data.get("анализ_качества_воздуха")
            if isinstance(air, dict) and air.get("aqi_index") is not None:
                lines.append(
                    f"🌫 Качество воздуха (AQI): {air.get('aqi_index')} — {air.get('aqi_label', 'оценка недоступна')}"
                )
        if isinstance(first_temp, (int, float)) and isinstance(second_temp, (int, float)):
            difference = abs(first_temp - second_temp)
            warmer = first_city if first_temp > second_temp else second_city
            if first_temp == second_temp:
                lines.append("\n🌡 Температура в городах одинаковая.")
            else:
                lines.append(f"\n🌡 В городе {warmer} теплее на {difference:.1f} °C.")
        return "\n".join(lines)

    @staticmethod
    def location(data: dict[str, Any]) -> str:
        name = data.get("город") or data.get("name") or "Местоположение"
        return (
            f"📍 {name}, {data.get('страна') or data.get('country', '')}\n"
            f"Широта: {data.get('широта', data.get('lat', '—'))}\n"
            f"Долгота: {data.get('долгота', data.get('lon', '—'))}"
        )

