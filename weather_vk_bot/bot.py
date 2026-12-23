"""Bot composition and VKBottle setup."""

import logging

from vkbottle import BaseMiddleware
from vkbottle.bot import Bot, Message

from weather_vk_bot.handlers import city_selection, comparison, follow_up, forecast, geo, help, menu, weather
from weather_vk_bot.services.state_manager import StateManager
from weather_vk_bot.services.weather_service import WeatherService

logger = logging.getLogger(__name__)


class IncomingMessageLoggingMiddleware(BaseMiddleware[Message]):
    """Log message metadata without storing user content or credentials."""

    async def pre(self) -> None:
        logger.info("VK message received: peer_id=%s from_id=%s", self.event.peer_id, self.event.from_id)


class VKWeatherBot:
    """Production-oriented VKBottle application facade."""

    def __init__(self, token: str, weather_service: WeatherService | None = None) -> None:
        self.bot = Bot(token)
        self.weather_service = weather_service or WeatherService()
        self.state_manager = StateManager(self.bot.state_dispenser)
        self.bot.labeler.message_view.register_middleware(IncomingMessageLoggingMiddleware)

        menu.register(self.bot, self.state_manager)
        comparison.register(self.bot, self.weather_service, self.state_manager)
        weather.register(self.bot, self.weather_service, self.state_manager)
        forecast.register(self.bot, self.weather_service, self.state_manager)
        geo.register(self.bot, self.weather_service, self.state_manager)
        help.register(self.bot, self.state_manager)
        city_selection.register(self.bot, self.weather_service, self.state_manager)
        follow_up.register(self.bot)

        logger.info("VKWeatherBot initialized with VKBottle Long Poll")

    def run(self) -> None:
        """Start the VK community bot Long Poll loop."""
        self.bot.run()
