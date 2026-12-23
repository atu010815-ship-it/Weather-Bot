"""Five-day forecast conversation flow."""

import logging

from openweatherapi import CityNotFoundError, OpenWeatherAPIError
from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import (
    ANOTHER_FORECAST,
    FORECAST,
    FORECAST_FIVE_DAYS,
    FORECAST_TODAY,
    build_follow_up_keyboard,
    build_forecast_type_keyboard,
    build_main_keyboard,
)
from weather_vk_bot.services.formatter import WeatherFormatter
from weather_vk_bot.handlers.city_selection import offer_city_choices
from weather_vk_bot.services.state_manager import StateManager, WeatherStates
from weather_vk_bot.services.weather_service import WeatherService

logger = logging.getLogger(__name__)


def register(bot: Bot, service: WeatherService, states: StateManager) -> None:
    @bot.on.message(text=[FORECAST, ANOTHER_FORECAST])
    async def ask_forecast_city(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.WAITING_FORECAST_TYPE)
        await message.answer(
            "Какой прогноз вы хотите получить: на текущую дату или на 5 дней?",
            keyboard=build_forecast_type_keyboard(),
        )

    @bot.on.message(state=WeatherStates.WAITING_FORECAST_TYPE, text=FORECAST_TODAY)
    async def ask_today_city(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.WAITING_FORECAST_TODAY_CITY)
        await message.answer("Для какого города показать погоду на сегодня?", keyboard=build_main_keyboard())

    @bot.on.message(state=WeatherStates.WAITING_FORECAST_TYPE, text=FORECAST_FIVE_DAYS)
    async def ask_five_day_city(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.WAITING_FORECAST_CITY)
        await message.answer("Для какого города показать прогноз на 5 дней?", keyboard=build_main_keyboard())

    @bot.on.message(state=WeatherStates.WAITING_FORECAST_TODAY_CITY)
    async def get_today_weather(message: Message) -> None:
        city = (message.text or "").strip()
        if not city:
            await message.answer("Ошибка ввода: отправьте название города текстом, например: Казань.", keyboard=build_main_keyboard())
            return
        try:
            if await offer_city_choices(message, city, "today", service, states):
                return
            result = await service.forecast(city, extended=True)
            await states.clear(message.peer_id)
            await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
            await message.answer(
                f"{WeatherFormatter.forecast_today(result)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                keyboard=build_follow_up_keyboard(),
            )
        except CityNotFoundError:
            await message.answer("Ошибка ввода: не нашёл такой город. Проверьте название и отправьте его ещё раз.", keyboard=build_main_keyboard())
        except OpenWeatherAPIError as exc:
            await states.clear(message.peer_id)
            logger.warning("Today's weather lookup failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось получить погоду. Проверьте подключение и попробуйте позже.", keyboard=build_main_keyboard())
        except Exception:
            await states.clear(message.peer_id)
            logger.exception("Unexpected today's weather error for peer_id=%s", message.peer_id)
            await message.answer("Сервис погоды временно недоступен. Попробуйте позже.", keyboard=build_main_keyboard())

    @bot.on.message(state=WeatherStates.WAITING_FORECAST_CITY)
    async def get_forecast(message: Message) -> None:
        city = (message.text or "").strip()
        if not city:
            await message.answer("Ошибка ввода: отправьте название города текстом, например: Казань.", keyboard=build_main_keyboard())
            return
        states.remember_request(message.peer_id, "five_day_forecast")
        try:
            if await offer_city_choices(message, city, "forecast", service, states):
                return
            result = await service.forecast(city, extended=True)
            await states.clear(message.peer_id)
            await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
            await message.answer(
                f"{WeatherFormatter.forecast(result)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                keyboard=build_follow_up_keyboard(),
            )
        except CityNotFoundError:
            await message.answer("Ошибка ввода: не нашёл такой город. Проверьте название и отправьте его ещё раз. Для отмены нажмите «🚪 Выход».", keyboard=build_main_keyboard())
        except OpenWeatherAPIError as exc:
            await states.clear(message.peer_id)
            logger.warning("Forecast lookup failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось получить прогноз. Проверьте подключение и попробуйте позже.", keyboard=build_main_keyboard())
        except Exception:
            await states.clear(message.peer_id)
            logger.exception("Unexpected forecast error for peer_id=%s", message.peer_id)
            await message.answer("Сервис прогноза временно недоступен. Попробуйте позже.", keyboard=build_main_keyboard())

