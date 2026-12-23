"""OpenWeatherMap client package."""

from .client import OpenWeatherAPI
from .exceptions import APIConnectionError, CityNotFoundError, OpenWeatherAPIError

__all__ = ["OpenWeatherAPI", "OpenWeatherAPIError", "CityNotFoundError", "APIConnectionError"]
