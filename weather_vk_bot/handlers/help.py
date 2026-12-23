"""Help and navigation messages."""

from vkbottle.bot import Bot, Message

from weather_vk_bot.keyboards.main_keyboard import HELP, build_main_keyboard
from weather_vk_bot.services.state_manager import StateManager, WeatherStates

HELP_TEXT = (
    "ℹ️ Возможности бота и порядок работы\n\n"
    "Чтобы запустить функцию, нажмите соответствующую кнопку в меню. Если бот попросит город, отправьте его название текстом. Если найдено несколько городов, выберите нужный вариант кнопкой.\n\n"
    "🌤 «Погода сейчас» — текущая погода и качество воздуха в выбранном городе.\n"
    "📅 «Прогноз 5 дней» — сначала выберите «На сегодня» или «На 5 дней», затем укажите город.\n"
    "📍 «Погода по гео-координатам» — отправьте геопозицию, введите координаты или название города. Можно указать город вместе с координатами, например: Москва 55.7558, 37.6173.\n"
    "⚖️ «Сравнить города» — по очереди укажите два разных города.\n\n"
    "После результата нажмите кнопку с дальнейшим действием. Для отмены и завершения диалога нажмите «🚪 Выход», для возврата в меню — «🏠 Главное меню»."
)


def register(bot: Bot, states: StateManager) -> None:
    @bot.on.message(text=HELP)
    async def show_help(message: Message) -> None:
        await states.set(message.peer_id, WeatherStates.MAIN_MENU)
        await message.answer(HELP_TEXT, keyboard=build_main_keyboard())

