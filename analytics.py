"""Расчёт описательной статистики и форматирование денежных значений."""

from math import isfinite
from statistics import fmean, median, pstdev, pvariance


def calculate_price_statistics(values):
    """Рассчитывает статистику по переданным ценам одной валюты.

    Некорректные, бесконечные и отрицательные значения игнорируются.
    Используется генеральная дисперсия, поскольку анализируется вся
    переданная совокупность актуальных предложений, а не выборка.
    """
    prices = []

    for raw_value in values:
        try:
            value = float(raw_value)
        except (TypeError, ValueError):
            continue

        if isfinite(value) and value >= 0:
            prices.append(value)

    if not prices:
        return None

    return {
        "count": len(prices),
        "mean": fmean(prices),
        "median": median(prices),
        "min": min(prices),
        "max": max(prices),
        "variance": pvariance(prices),
        "std_dev": pstdev(prices),
    }


def format_price(value, currency="RUB"):
    """Форматирует цену с явным обозначением валюты.

    Не-RUB валюты выводятся ISO-кодом, чтобы символы вроде $ не скрывали
    конкретную валюту и чтобы разные валюты никогда не выглядели одинаково.
    """
    if value is None:
        return "—"

    try:
        amount = float(value)
    except (TypeError, ValueError):
        return "—"

    if not isfinite(amount):
        return "—"

    number = (
        f"{amount:,.2f}" if abs(amount - round(amount)) > 0.000001
        else f"{amount:,.0f}"
    )
    number = number.replace(",", " ").replace(".", ",")

    code = (currency or "RUB").upper()
    if code == "RUB":
        return f"{number} ₽"
    return f"{number} {code}"
