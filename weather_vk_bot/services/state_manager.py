"""FSM definitions and state helpers."""

from typing import Any

from vkbottle import BaseStateGroup
from vkbottle.tools import CtxStorage


class WeatherStates(BaseStateGroup):
    MAIN_MENU = "main_menu"
    WAITING_CITY = "waiting_city"
    WAITING_FORECAST_CITY = "waiting_forecast_city"
    WAITING_FORECAST_TODAY_CITY = "waiting_forecast_today_city"
    WAITING_FORECAST_TYPE = "waiting_forecast_type"
    WAITING_GEO = "waiting_geo"
    WAITING_COMPARE_FIRST = "waiting_compare_first"
    WAITING_COMPARE_SECOND = "waiting_compare_second"
    WAITING_FOLLOW_UP = "waiting_follow_up"
    WAITING_CITY_SELECTION = "waiting_city_selection"


class StateManager:
    """Wrap VKBottle StateDispenser and keep lightweight request context."""

    def __init__(self, state_dispenser: Any) -> None:
        self.state_dispenser = state_dispenser
        self.context = CtxStorage()
        self.pending_comparison: dict[int, tuple[str, dict[str, Any]]] = {}
        self.pending_city_choices: dict[int, dict[str, Any]] = {}

    async def set(self, peer_id: int, state: str) -> None:
        await self.state_dispenser.set(peer_id, state)

    async def clear(self, peer_id: int) -> None:
        await self.state_dispenser.delete(peer_id)

    def remember_request(self, peer_id: int, action: str) -> None:
        """Store metadata only for the lifetime of the current event context."""
        self.context.set("weather_request", {"peer_id": peer_id, "action": action})

