"""VK geo attachment and typed-coordinate flow."""

import logging
import re

from openweatherapi import CityNotFoundError, OpenWeatherAPIError
from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import ANOTHER_GEO, GEO, build_follow_up_keyboard, build_main_keyboard
from weather_vk_bot.services.formatter import WeatherFormatter
from weather_vk_bot.handlers.city_selection import offer_city_choices
from weather_vk_bot.services.state_manager import StateManager, WeatherStates
from weather_vk_bot.services.weather_service import WeatherService

logger = logging.getLogger(__name__)
COORDINATE_NUMBER = r"-?\d+(?:[.,]\d+)?"
COORDINATES_RE = re.compile(
    rf"^\s*(?P<lat>{COORDINATE_NUMBER})\s*(?:,|\s)\s*(?P<lon>{COORDINATE_NUMBER})\s*$"
)
CITY_COORDINATES_RE = re.compile(
    rf"^\s*(?P<city>.+?)(?:\s*[,;:]\s*|\s+)(?P<lat>{COORDINATE_NUMBER})"
    rf"\s*(?:,|\s)\s*(?P<lon>{COORDINATE_NUMBER})\s*$"
)


def parse_coordinates_input(text: str) -> tuple[float, float, str | None] | None:
    """Parse coordinates alone or a city followed by coordinates."""
    match = CITY_COORDINATES_RE.match(text)
    if match:
        city = match.group("city").strip(" ,;:") or None
    else:
        match = COORDINATES_RE.match(text)
        city = None
    if not match:
        return None
    try:
        lat = float(match.group("lat").replace(",", "."))
        lon = float(match.group("lon").replace(",", "."))
        return lat, lon, city
    except ValueError:
        return None


def parse_coordinates(text: str) -> tuple[float, float] | None:
    """Parse '55.7558,37.6173' or '55.7558 37.6173'."""
    parsed = parse_coordinates_input(text)
    return parsed[:2] if parsed else None


def register(bot: Bot, service: WeatherService, states: StateManager) -> None:
    @bot.on.message(text=[GEO, ANOTHER_GEO])
    async def ask_for_geo(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.WAITING_GEO)
        await message.answer(
            "Отправьте геопозицию через 📎 → Геопозиция или введите координаты:\n"
            "55.7558, 37.6173\n"
            "Или укажите город вместе с координатами: Москва 55.7558, 37.6173.\n\n"
            "Координаты можно разделить пробелом.\n"
            "Или просто введите название города.",
            keyboard=build_main_keyboard(),
        )

    @bot.on.message(state=WeatherStates.WAITING_GEO)
    async def get_weather_by_geo(message: Message) -> None:
        city = None
        if message.geo:
            try:
                coordinates = message.geo.coordinates
                lat = float(coordinates.latitude)
                lon = float(coordinates.longitude)
            except (AttributeError, TypeError, ValueError):
                await message.answer("Ошибка геолокации: VK прислал неполные данные. Отправьте координаты текстом, например: 55.7558, 37.6173.", keyboard=build_main_keyboard())
                return
        else:
            user_text = (message.text or "").strip()
            parsed = parse_coordinates_input(user_text)
            if not parsed:
                if not user_text:
                    await message.answer(
                        "Ошибка ввода: отправьте название города или координаты, например 55.7558, 37.6173.",
                        keyboard=build_main_keyboard(),
                    )
                    return
                try:
                    if await offer_city_choices(message, user_text, "geo_city", service, states):
                        return
                    result = await service.current(user_text, extended=True)
                    await states.clear(message.peer_id)
                    await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
                    await message.answer(
                        f"{WeatherFormatter.current(result, extended=True)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                        keyboard=build_follow_up_keyboard(),
                    )
                except CityNotFoundError:
                    await message.answer(
                        "Не распознал ввод как координаты и не нашёл такой город. Введите название города или координаты в формате 55.7558, 37.6173.",
                        keyboard=build_main_keyboard(),
                    )
                except OpenWeatherAPIError as exc:
                    logger.warning("City lookup in geo flow failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
                    await message.answer("Не удалось получить погоду. Проверьте подключение и попробуйте ещё раз.", keyboard=build_main_keyboard())
                except Exception:
                    logger.exception("Unexpected city lookup in geo flow for peer_id=%s", message.peer_id)
                    await message.answer("Сервис погоды временно недоступен. Попробуйте ещё раз.", keyboard=build_main_keyboard())
                return
            lat, lon, city = parsed

        states.remember_request(message.peer_id, "weather_by_coordinates")
        try:
            result = await service.by_coordinates(lat, lon, extended=True)
            if not message.geo and city:
                location = result.get("местоположение")
                result["местоположение"] = {**location, "name": city} if isinstance(location, dict) else {"name": city}
            await states.clear(message.peer_id)
            await states.set(message.peer_id, WeatherStates.WAITING_FOLLOW_UP)
            await message.answer(
                f"{WeatherFormatter.current(result, extended=True)}\n\nЧто дальше? Выберите действие или нажмите «🚪 Выход».",
                keyboard=build_follow_up_keyboard(),
            )
        except ValueError as exc:
            await message.answer(f"Ошибка ввода: неверные координаты ({exc}). Широта должна быть от −90 до 90, долгота — от −180 до 180. Попробуйте ещё раз.", keyboard=build_main_keyboard())
        except OpenWeatherAPIError as exc:
            await states.clear(message.peer_id)
            logger.warning("Coordinate weather lookup failed for peer_id=%s (%s)", message.peer_id, type(exc).__name__)
            await message.answer("Не удалось определить погоду по координатам. Проверьте подключение и попробуйте позже.", keyboard=build_main_keyboard())
        except Exception:
            await states.clear(message.peer_id)
            logger.exception("Unexpected coordinate-weather error for peer_id=%s", message.peer_id)
            await message.answer("Сервис погоды временно недоступен. Попробуйте позже.", keyboard=build_main_keyboard())

