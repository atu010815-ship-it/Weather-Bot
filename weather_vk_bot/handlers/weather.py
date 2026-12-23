"""Current weather message flow."""

import logging

from openweatherapi import CityNotFoundError, OpenWeatherAPIError
from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import (
    ANOTHER_WEATHER,
    WEATHER,
    build_follow_up_keyboard,
    build_main_keyboard,
)
from weather_vk_bot.services.formatter import WeatherFormatter
from weather_vk_bot.handlers.city_selection import offer_city_choices
from weather_vk_bot.services.state_manager import StateManager, WeatherStates
from weather_vk_bot.services.weather_service import WeatherService

logger = logging.getLogger(__name__)


def register(bot: Bot, service: WeatherService, states: StateManager) -> None:
    @bot.on.message(text=[WEATHER, ANOTHER_WEATHER])
    async def ask_city(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.WAITING_CITY)
        await message.answer("Введите название города:", keyboard=build_main_keyboard())

    @bot.on.message(state=WeatherStates.WAITING_CITY)
    async def get_current_weather(message: Message) -> None:
        city = (message.text or "").strip()
        if not city:
            await message.answer("Ошибка ввода: отправьте название города текстом, например: Казань.", keyboard=build_main_keyboard())
            return
        states.remember_request(message.peer_id, "current_weather")
        try:
            if await offer_city_choices(message, city, "current", service, states):
                return
            result = await service.current(city, extended=True)
            await states.clear(message.peer_id)
            await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
            await message.answer(
                f"{WeatherFormatter.current(result, extended=True)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                keyboard=build_follow_up_keyboard(),
            )
        except CityNotFoundError:
            await message.answer("Ошибка ввода: не нашёл такой город. Проверьте название и отправьте его ещё раз. Для отмены нажмите «🚪 Выход».", keyboard=build_main_keyboard())
        except OpenWeatherAPIError as exc:
            await states.clear(message.peer_id)
            logger.warning("Weather lookup failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось получить погоду. Проверьте подключение и попробуйте позже.", keyboard=build_main_keyboard())
        except Exception:
            await states.clear(message.peer_id)
            logger.exception("Unexpected current-weather error for peer_id=%s", message.peer_id)
            await message.answer("Сервис погоды временно недоступен. Попробуйте позже.", keyboard=build_main_keyboard())


