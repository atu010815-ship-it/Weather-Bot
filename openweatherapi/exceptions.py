"""Exceptions raised by the OpenWeatherMap client."""


class OpenWeatherAPIError(Exception):
    """Base exception for client and API failures."""


class CityNotFoundError(OpenWeatherAPIError):
    """Raised when direct geocoding returns no city."""


class APIConnectionError(OpenWeatherAPIError):
    """Raised for HTTP failures or invalid API responses."""
