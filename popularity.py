"""Получение и анализ наблюдений поискового интереса."""

from math import isfinite
from statistics import fmean, median

from database.db import get_connection


METRIC = "interest_index"
UNIT = "relative_index_0_100"
DEFAULT_RECENT_PERIODS = 13


def get_popularity_sources():
    """Возвращает наборы данных и период наблюдений для каждого источника."""
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                s.id,
                s.name,
                s.url,
                s.description,
                COUNT(po.id) AS observations_count,
                MIN(po.observed_at) AS first_date,
                MAX(po.observed_at) AS last_date
            FROM popularity_observations po
            JOIN sources s ON s.id = po.source_id
            WHERE po.metric = ? AND po.unit = ?
                AND po.tracked_item_id IS NOT NULL
            GROUP BY s.id, s.name, s.url, s.description
            ORDER BY s.name
            """,
            (METRIC, UNIT),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_popularity_items(source_id):
    """Возвращает товары, присутствующие в выбранном наборе данных."""
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                ti.id,
                ti.name,
                ti.category,
                COUNT(po.id) AS observations_count
            FROM popularity_observations po
            JOIN tracked_items ti ON ti.id = po.tracked_item_id
            WHERE po.source_id = ?
                AND po.metric = ?
                AND po.unit = ?
            GROUP BY ti.id, ti.name, ti.category
            ORDER BY ti.name
            """,
            (source_id, METRIC, UNIT),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_popularity_history(source_id, tracked_item_id=None):
    """Возвращает временной ряд из одного выбранного источника."""
    query = """
        SELECT
            ti.id AS tracked_item_id,
            ti.name AS item_name,
            po.value,
            po.unit,
            po.observed_at
        FROM popularity_observations po
        JOIN tracked_items ti ON ti.id = po.tracked_item_id
        WHERE po.source_id = ?
            AND po.metric = ?
            AND po.unit = ?
    """
    params = [source_id, METRIC, UNIT]

    if tracked_item_id is not None:
        query += " AND po.tracked_item_id = ?"
        params.append(tracked_item_id)

    query += " ORDER BY po.observed_at, ti.name"

    connection = get_connection()

    try:
        rows = connection.execute(query, params).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def calculate_popularity_summary(observations, recent_periods=DEFAULT_RECENT_PERIODS):
    """Рассчитывает сводные показатели для одного товара.

    Сравниваются последние N наблюдений с непосредственно предшествующими
    N наблюдениями. Для недельной выгрузки Google Trends N=13 означает
    примерно три месяца. Результат описывает индекс поискового интереса,
    а не продажи или количество покупок.
    """
    if recent_periods <= 0:
        raise ValueError("recent_periods должен быть положительным числом.")

    valid_rows = []

    for row in observations:
        try:
            value = float(row["value"])
            observed_at = str(row["observed_at"])
        except (KeyError, TypeError, ValueError):
            continue

        if isfinite(value) and 0 <= value <= 100 and observed_at:
            valid_rows.append({
                "value": value,
                "observed_at": observed_at,
            })

    valid_rows.sort(key=lambda row: row["observed_at"])

    if not valid_rows:
        return None

    values = [row["value"] for row in valid_rows]
    peak = max(valid_rows, key=lambda row: row["value"])
    recent = valid_rows[-recent_periods:]
    previous = valid_rows[-2 * recent_periods:-recent_periods]

    recent_average = fmean(row["value"] for row in recent)
    previous_average = (
        fmean(row["value"] for row in previous)
        if len(previous) == recent_periods
        else None
    )

    difference = (
        recent_average - previous_average
        if previous_average is not None
        else None
    )

    percentage = None
    if previous_average not in (None, 0):
        percentage = difference / previous_average * 100

    return {
        "observations_count": len(valid_rows),
        "average": fmean(values),
        "median": median(values),
        "maximum": peak["value"],
        "peak_date": peak["observed_at"],
        "first_date": valid_rows[0]["observed_at"],
        "last_date": valid_rows[-1]["observed_at"],
        "recent_average": recent_average,
        "previous_average": previous_average,
        "difference": difference,
        "percentage_change": percentage,
        "recent_observations": len(recent),
        "comparison_available": previous_average is not None,
    }
