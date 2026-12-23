"""Two-city current weather comparison flow."""

import logging

from openweatherapi import CityNotFoundError, OpenWeatherAPIError
from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import COMPARE, build_follow_up_keyboard, build_main_keyboard
from weather_vk_bot.services.formatter import WeatherFormatter
from weather_vk_bot.handlers.city_selection import offer_city_choices
from weather_vk_bot.services.state_manager import StateManager, WeatherStates
from weather_vk_bot.services.weather_service import WeatherService

logger = logging.getLogger(__name__)


def register(bot: Bot, service: WeatherService, states: StateManager) -> None:
    @bot.on.message(text=COMPARE)
    async def ask_first_city(message: Message) -> None:
        states.pending_comparison.pop(message.peer_id, None)
        await states.set(message.peer_id, WeatherStates.WAITING_COMPARE_FIRST)
        await message.answer("Введите первый город для сравнения:", keyboard=build_main_keyboard())

    @bot.on.message(state=WeatherStates.WAITING_COMPARE_FIRST)
    async def receive_first_city(message: Message) -> None:
        city = (message.text or "").strip()
        if not city:
            await message.answer("Ошибка ввода: отправьте название первого города текстом.", keyboard=build_main_keyboard())
            return
        try:
            if await offer_city_choices(message, city, "compare_first", service, states):
                return
            first_weather = await service.current(city, extended=True)
        except CityNotFoundError:
            await message.answer("Ошибка ввода: не нашёл такой город. Проверьте название и введите первый город ещё раз.", keyboard=build_main_keyboard())
            return
        except OpenWeatherAPIError as exc:
            logger.warning("First city lookup failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось проверить город. Проверьте подключение и попробуйте ещё раз.", keyboard=build_main_keyboard())
            return
        except Exception:
            logger.exception("Unexpected first city lookup error for peer_id=%s", message.peer_id)
            await message.answer("Сервис погоды временно недоступен. Попробуйте ещё раз.", keyboard=build_main_keyboard())
            return

        states.pending_comparison[message.peer_id] = (city, first_weather)
        await states.set(message.peer_id, WeatherStates.WAITING_COMPARE_SECOND)
        await message.answer(f"Первый город: {city}. Теперь введите второй город:", keyboard=build_main_keyboard())

    @bot.on.message(state=WeatherStates.WAITING_COMPARE_SECOND)
    async def receive_second_city(message: Message) -> None:
        second_city = (message.text or "").strip()
        pending = states.pending_comparison.get(message.peer_id)
        if not second_city:
            await message.answer("Ошибка ввода: отправьте название второго города текстом.", keyboard=build_main_keyboard())
            return
        if not pending:
            await states.clear(message.peer_id)
            await message.answer("Сценарий сравнения сброшен. Нажмите «⚖️ Сравнить города», чтобы начать заново.", keyboard=build_main_keyboard())
            return
        first_city, first = pending
        if first_city.casefold() == second_city.casefold():
            await message.answer("Укажите другой город: для сравнения нужны два разных города.", keyboard=build_main_keyboard())
            return

        try:
            if await offer_city_choices(message, second_city, "compare_second", service, states):
                return
            second = await service.current(second_city, extended=True)
            await states.clear(message.peer_id)
            await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
            states.pending_comparison.pop(message.peer_id, None)
            await message.answer(
                f"{WeatherFormatter.comparison(first, second)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                keyboard=build_follow_up_keyboard(),
            )
        except CityNotFoundError:
            await message.answer(
                "Ошибка ввода: не удалось найти один из городов. Проверьте написание и отправьте второй город ещё раз.",
                keyboard=build_main_keyboard(),
            )
        except OpenWeatherAPIError as exc:
            logger.warning("Weather comparison failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось сравнить погоду. Проверьте подключение и попробуйте ещё раз.", keyboard=build_main_keyboard())
        except Exception:
            logger.exception("Unexpected weather comparison error for peer_id=%s", message.peer_id)
            await message.answer("Сервис погоды временно недоступен. Попробуйте ещё раз.", keyboard=build_main_keyboard())

