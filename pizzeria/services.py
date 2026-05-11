import logging
from datetime import date

import requests

logger = logging.getLogger(__name__)


def get_currency_rates():
    """
    External API #1.
    Gets BYN exchange rates from Frankfurter API.
    """
    url = "https://api.frankfurter.dev/v1/latest"
    params = {
        "base": "EUR",
        "symbols": "USD,PLN",
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        return {
            "success": True,
            "base": data.get("base", "EUR"),
            "date": data.get("date"),
            "rates": data.get("rates", {}),
        }
    except requests.RequestException as error:
        logger.warning("Currency API error: %s", error)

        return {
            "success": False,
            "base": "EUR",
            "date": None,
            "rates": {},
            "error": "Не удалось получить курсы валют.",
        }


def get_belarus_holidays():
    """
    External API #2.
    Gets public holidays for Belarus from Nager.Date API.
    """
    current_year = date.today().year
    url = f"https://date.nager.at/api/v3/PublicHolidays/{current_year}/BY"

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        holidays = response.json()

        return {
            "success": True,
            "year": current_year,
            "holidays": holidays[:5],
        }
    except requests.RequestException as error:
        logger.warning("Holiday API error: %s", error)

        return {
            "success": False,
            "year": current_year,
            "holidays": [],
            "error": "Не удалось получить календарь праздников.",
        }