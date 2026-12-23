"""Application entry point for the VK community weather bot."""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from weather_vk_bot.bot import VKWeatherBot


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    load_dotenv(project_root / ".env")
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    token = os.getenv("VK_BOT_TOKEN")
    if not token:
        raise RuntimeError("Не задан VK_BOT_TOKEN в .env")
    if not (os.getenv("OPENWEATHER_API_KEY") or os.getenv("API_KEY")):
        raise RuntimeError("Не задан OPENWEATHER_API_KEY в .env")

    VKWeatherBot(token).run()


if __name__ == "__main__":
    main()
