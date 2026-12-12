"""Функции расчёта описательной статистики цен."""

from math import isfinite
from statistics import fmean, median, pstdev, pvariance


def calculate_price_statistics(values):
    """Рассчитывает статистику по последним наблюдаемым ценам.

    Некорректные, бесконечные и отрицательные значения игнорируются.
    Используется генеральная дисперсия, так как анализируется вся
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
