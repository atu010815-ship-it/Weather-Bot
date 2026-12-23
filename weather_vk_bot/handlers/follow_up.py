"""Prompt users to choose an available reply keyboard button."""

from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import (
    build_follow_up_keyboard,
    build_forecast_type_keyboard,
    build_main_keyboard,
)
from weather_vk_bot.services.state_manager import WeatherStates


def register(bot: Bot) -> None:
    @bot.on.message(state=WeatherStates.MAIN_MENU)
    async def prompt_for_menu_button(message: Message) -> None:
        await message.answer(
            "Не распознал команду. Выберите действие кнопкой ниже.",
            keyboard=build_main_keyboard(),
        )

    @bot.on.message(state=WeatherStates.WAITING_FORECAST_TYPE)
    async def prompt_for_forecast_type(message: Message) -> None:
        await message.answer(
            "Выберите вариант прогноза одной из кнопок ниже.",
            keyboard=build_forecast_type_keyboard(),
        )

    @bot.on.message(state=WeatherStates.WAITING_FOLLOW_UP)
    async def prompt_for_button(message: Message) -> None:
        await message.answer(
            "Чтобы продолжить, нажмите подходящую кнопку ниже.",
            keyboard=build_follow_up_keyboard(),
        )

