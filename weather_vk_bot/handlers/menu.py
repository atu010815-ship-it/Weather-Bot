"""Main menu and inline callback handlers."""

import logging

from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import BACK, EXIT, HOME, START, build_main_keyboard
from weather_vk_bot.services.state_manager import StateManager, WeatherStates

logger = logging.getLogger(__name__)
WELCOME = "Привет! Я помогу узнать погоду, прогноз и качество воздуха. Выберите действие:"


def register(bot: Bot, states: StateManager) -> None:
    @bot.on.message(text=["Начать", START, HOME, BACK])
    async def show_main_menu(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.MAIN_MENU)
        await message.answer(WELCOME, keyboard=build_main_keyboard())
        logger.info("Main menu shown: peer_id=%s", message.peer_id)

    @bot.on.message(text=EXIT)
    async def exit_dialog(message: Message) -> None:
        await states.clear(message.peer_id)
        await message.answer(
            "Диалог завершён. Нажмите «🚀 Начать», чтобы открыть меню.",
            keyboard=build_main_keyboard(),
        )


