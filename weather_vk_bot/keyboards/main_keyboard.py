"""Persistent main menu keyboard."""

from vkbottle import Keyboard, KeyboardButtonColor, Text

WEATHER = "🌤 Погода сейчас"
FORECAST = "📅 Прогноз 5 дней"
GEO = "📍 Погода по гео-координатам"
HELP = "ℹ️ Помощь"
HOME = "🏠 Главное меню"
BACK = "⬅️ Назад"
START = "🚀 Начать"
EXIT = "🚪 Выход"
ANOTHER_WEATHER = "🌤 Другая погода"
ANOTHER_FORECAST = "📅 Другой прогноз"
ANOTHER_GEO = "📍 Другая геолокация"
COMPARE = "⚖️ Сравнить города"
FORECAST_TODAY = "📅 На сегодня"
FORECAST_FIVE_DAYS = "🗓 На 5 дней"


def build_main_keyboard() -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    keyboard.add(Text(WEATHER), color=KeyboardButtonColor.PRIMARY)
    keyboard.add(Text(FORECAST), color=KeyboardButtonColor.PRIMARY)
    keyboard.row()
    keyboard.add(Text(GEO), color=KeyboardButtonColor.POSITIVE)
    keyboard.row()
    keyboard.add(Text(COMPARE), color=KeyboardButtonColor.SECONDARY)
    keyboard.row()
    keyboard.add(Text(HELP), color=KeyboardButtonColor.SECONDARY)
    keyboard.add(Text(BACK), color=KeyboardButtonColor.SECONDARY)
    keyboard.add(Text(HOME), color=KeyboardButtonColor.SECONDARY)
    keyboard.row()
    keyboard.add(Text(START), color=KeyboardButtonColor.POSITIVE)
    keyboard.add(Text(EXIT), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json()


def build_follow_up_keyboard() -> str:
    """Offer the most common next actions after returning a result."""
    keyboard = Keyboard(one_time=False, inline=False)
    keyboard.add(Text(ANOTHER_WEATHER), color=KeyboardButtonColor.PRIMARY)
    keyboard.add(Text(ANOTHER_FORECAST), color=KeyboardButtonColor.PRIMARY)
    keyboard.row()
    keyboard.add(Text(ANOTHER_GEO), color=KeyboardButtonColor.POSITIVE)
    keyboard.row()
    keyboard.add(Text(COMPARE), color=KeyboardButtonColor.SECONDARY)
    keyboard.row()
    keyboard.add(Text(HOME), color=KeyboardButtonColor.SECONDARY)
    keyboard.add(Text(EXIT), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json()


def build_forecast_type_keyboard() -> str:
    """Choose whether to show today's weather or a five-day forecast."""
    keyboard = Keyboard(one_time=False, inline=False)
    keyboard.add(Text(FORECAST_TODAY), color=KeyboardButtonColor.PRIMARY)
    keyboard.add(Text(FORECAST_FIVE_DAYS), color=KeyboardButtonColor.POSITIVE)
    keyboard.row()
    keyboard.add(Text(HOME), color=KeyboardButtonColor.SECONDARY)
    keyboard.add(Text(EXIT), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json()
