"""Disambiguate city names and resume the selected weather action."""

import logging
from typing import Any

from openweatherapi import OpenWeatherAPIError
from vkbottle import Keyboard, KeyboardButtonColor, Text
from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import build_follow_up_keyboard, build_main_keyboard
from weather_vk_bot.services.formatter import WeatherFormatter
from weather_vk_bot.services.state_manager import StateManager, WeatherStates
from weather_vk_bot.services.weather_service import WeatherService

logger = logging.getLogger(__name__)


def _candidate_label(place: dict[str, Any], index: int) -> str:
    name = str(place.get("name") or "Город")
    details = [str(place["state"])] if place.get("state") else []
    country = str(place.get("country") or "").upper()
    if country:
        details.append(country)
    label = f"{name} — {', '.join(details)}" if details else name
    return label[:40] if label else f"Вариант {index}"


def _choice_keyboard(options: list[dict[str, Any]]) -> tuple[str, dict[str, dict[str, Any]]]:
    keyboard = Keyboard(one_time=False, inline=False)
    choices: dict[str, dict[str, Any]] = {}
    for index, place in enumerate(options, start=1):
        label = _candidate_label(place, index)
        if label in choices:
            label = f"{label[:34]} ({index})"
        choices[label] = place
        keyboard.add(Text(label), color=KeyboardButtonColor.PRIMARY)
        keyboard.row()
    keyboard.row()
    keyboard.add(Text("🚪 Выход"), color=KeyboardButtonColor.NEGATIVE)
    return keyboard.get_json(), choices


async def offer_city_choices(
    message: Message,
    city: str,
    action: str,
    service: WeatherService,
    states: StateManager,
) -> bool:
    """Show a choice keyboard if the query resolves to multiple places."""
    candidates = await service.find_cities(city)
    if len(candidates) <= 1:
        return False
    keyboard, choices = _choice_keyboard(candidates)
    states.pending_city_choices[message.peer_id] = {"action": action, "choices": choices}
    await states.set(message.peer_id, WeatherStates.WAITING_CITY_SELECTION)
    await message.answer("Нашёл несколько городов. Выберите нужный вариант:", keyboard=keyboard)
    return True


def register(bot: Bot, service: WeatherService, states: StateManager) -> None:
    @bot.on.message(state=WeatherStates.WAITING_CITY_SELECTION)
    async def select_city(message: Message) -> None:
        pending = states.pending_city_choices.get(message.peer_id)
        if not pending:
            await states.clear(message.peer_id)
            await message.answer("Выбор города сброшен. Начните запрос заново.", keyboard=build_main_keyboard())
            return
        choice = (message.text or "").strip()
        place = pending["choices"].get(choice)
        if not place:
            if choice == "🚪 Выход":
                states.pending_city_choices.pop(message.peer_id, None)
                await states.clear(message.peer_id)
                await message.answer("Диалог завершён. Нажмите «🚀 Начать», чтобы открыть меню.", keyboard=build_main_keyboard())
            else:
                await message.answer("Выберите один из предложенных городов кнопкой ниже.", keyboard=_choice_keyboard(list(pending["choices"].values()))[0])
            return

        action = pending["action"]
        lat, lon = float(place["lat"]), float(place["lon"])
        city = str(place.get("name") or choice)
        region = place.get("state")
        if region and str(region).casefold() not in city.casefold():
            city = f"{city} ({region})"
        country = place.get("country")
        try:
            if action in {"current", "geo_city", "compare_first", "compare_second"}:
                result = await service.by_coordinates(lat, lon, extended=True)
                # Keep the selected city's coordinates in the extended response.
                result.pop("местоположение", None)
                result["город"] = city
                if country:
                    result["страна"] = country
            else:
                result = await service.forecast_by_coordinates(lat, lon, extended=True)
                result["город"] = city
                if country:
                    result["страна"] = country

            states.pending_city_choices.pop(message.peer_id, None)
            if action == "compare_first":
                states.pending_comparison[message.peer_id] = (city, result)
                await states.set(message.peer_id, WeatherStates.WAITING_COMPARE_SECOND)
                await message.answer(f"Первый город: {city}. Теперь введите второй город:", keyboard=build_main_keyboard())
            elif action == "compare_second":
                first_city, first = states.pending_comparison.pop(message.peer_id)
                await states.clear(message.peer_id)
                await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
                await message.answer(
                    f"{WeatherFormatter.comparison(first, result)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                    keyboard=build_follow_up_keyboard(),
                )
            else:
                await states.clear(message.peer_id)
                await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
                if action == "today":
                    formatted = WeatherFormatter.forecast_today(result)
                elif action == "forecast":
                    formatted = WeatherFormatter.forecast(result)
                else:
                    formatted = WeatherFormatter.current(result, extended=True)
                await message.answer(
                    f"{formatted}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                    keyboard=build_follow_up_keyboard(),
                )
        except OpenWeatherAPIError as exc:
            logger.warning("Selected city lookup failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось получить данные по выбранному городу. Попробуйте выбрать его ещё раз.", keyboard=build_main_keyboard())
        except Exception:
            logger.exception("Unexpected selected city lookup error for peer_id=%s", message.peer_id)
            await message.answer("Сервис временно недоступен. Попробуйте ещё раз.", keyboard=build_main_keyboard())

