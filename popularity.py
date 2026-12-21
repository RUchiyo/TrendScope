"""Получение и анализ фактических и демонстрационных рядов интереса.

Фактические данные Google Trends и иллюстративные данные имеют разные
metric/unit и всегда выбираются как отдельные наборы.
"""

from math import isfinite
from statistics import fmean, median

from database.db import get_connection


METRIC = "interest_index"
UNIT = "relative_index_0_100"
DEMO_METRIC = "illustrative_interest_index"
DEMO_UNIT = "synthetic_relative_index_0_100"
WIKIMEDIA_METRIC = "wikimedia_pageviews_weekly"
MARKET_METRICS = (
    "wordstat_squish_dumpling_queries_monthly",
    "wordstat_dumpling_antistress_queries_monthly",
    "ozon_search_users_weekly",
    "ozon_average_price_rub",
    "ozon_add_to_cart_conversion_growth_pct",
    "wb_dumpling_turnover_growth_factor",
    "wb_dumpling_units_growth_factor",
    "wb_blind_box_units_growth_pct",
    "avito_winx_sales_growth_factor",
    "avito_monster_high_sales_growth_factor",
    "avito_twilight_figures_sales_growth_factor",
)
SUPPORTED_METRICS = (METRIC, DEMO_METRIC, WIKIMEDIA_METRIC, *MARKET_METRICS)

METRIC_LABELS = {
    "interest_index": "Google Trends — относительный индекс",
    "illustrative_interest_index": "Учебный демонстрационный индекс",
    "wikimedia_pageviews_weekly": "Просмотры статьи Wikipedia за неделю",
    "wordstat_squish_dumpling_queries_monthly": "Wordstat: запрос «сквиш пельмень»",
    "wordstat_dumpling_antistress_queries_monthly": "Wordstat: запрос «пельмень антистресс»",
    "ozon_search_users_weekly": "Ozon: пользователи поиска за неделю",
    "ozon_average_price_rub": "Ozon: средняя цена по запросу",
    "ozon_add_to_cart_conversion_growth_pct": "Ozon: изменение добавления в корзину",
    "wb_dumpling_turnover_growth_factor": "Wildberries: рост оборота сквишей-пельменей",
    "wb_dumpling_units_growth_factor": "Wildberries: рост количества проданных сквишей-пельменей",
    "wb_blind_box_units_growth_pct": "Wildberries: рост продаж blind box",
    "avito_winx_sales_growth_factor": "Avito: динамика продаж Winx",
    "avito_monster_high_sales_growth_factor": "Avito: динамика продаж Monster High",
    "avito_twilight_figures_sales_growth_factor": "Avito: динамика продаж фигурок Twilight",
}


def metric_display_name(metric):
    """Человекочитаемое название метрики для интерфейса."""
    return METRIC_LABELS.get(metric, metric.replace("_", " "))


def has_multiple_observation_dates(observations):
    """True, если набор содержит значения как минимум за две разные даты."""
    dates = {
        str(row.get("observed_at"))[:10]
        for row in observations
        if row.get("observed_at") is not None
    }
    return len(dates) >= 2
DEFAULT_RECENT_PERIODS = 13


def get_popularity_sources():
    """Возвращает наборы данных с периодом, метрикой и типом данных."""
    connection = get_connection()

    try:
        placeholders = ",".join("?" for _ in SUPPORTED_METRICS)
        rows = connection.execute(
            f"""
            SELECT
                s.id,
                s.name,
                s.url,
                s.description,
                po.metric,
                po.unit,
                COUNT(po.id) AS observations_count,
                MIN(po.observed_at) AS first_date,
                MAX(po.observed_at) AS last_date
            FROM popularity_observations po
            JOIN sources s ON s.id = po.source_id
            WHERE po.metric IN ({placeholders})
                AND po.tracked_item_id IS NOT NULL
            GROUP BY
                s.id, s.name, s.url, s.description, po.metric, po.unit
            ORDER BY
                CASE WHEN po.metric = ? THEN 0 ELSE 1 END,
                s.name
            """,
            (*SUPPORTED_METRICS, METRIC),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def _get_source_metric_unit(connection, source_id):
    """Определяет метрику и единицу измерения набора источника."""
    row = connection.execute(
        """
        SELECT DISTINCT metric, unit
        FROM popularity_observations
        WHERE source_id = ?
        ORDER BY metric, unit
        LIMIT 1
        """,
        (source_id,),
    ).fetchone()

    if row is None:
        return METRIC, UNIT

    return row["metric"], row["unit"]


def get_popularity_items(source_id, metric=None, unit=None):
    """Возвращает товарные темы, присутствующие в выбранном наборе."""
    connection = get_connection()

    try:
        if metric is None or unit is None:
            metric, unit = _get_source_metric_unit(connection, source_id)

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
            (source_id, metric, unit),
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_popularity_history(source_id, tracked_item_id=None, metric=None, unit=None):
    """Возвращает временной ряд из одного выбранного набора данных."""
    connection = get_connection()

    try:
        if metric is None or unit is None:
            metric, unit = _get_source_metric_unit(connection, source_id)

        query = """
            SELECT
                ti.id AS tracked_item_id,
                ti.name AS item_name,
                po.value,
                po.unit,
                po.metric,
                po.observed_at
            FROM popularity_observations po
            JOIN tracked_items ti ON ti.id = po.tracked_item_id
            WHERE po.source_id = ?
                AND po.metric = ?
                AND po.unit = ?
        """
        params = [source_id, metric, unit]

        if tracked_item_id is not None:
            query += " AND po.tracked_item_id = ?"
            params.append(tracked_item_id)

        query += " ORDER BY po.observed_at, ti.name"
        rows = connection.execute(query, params).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()


def calculate_popularity_summary(
    observations,
    recent_periods=DEFAULT_RECENT_PERIODS,
):
    """Рассчитывает сводные показатели для одного товара.

    Сравниваются последние N наблюдений с предшествующими N наблюдениями.
    Для недельной выгрузки N=13 означает примерно три месяца. Функция
    одинаково рассчитывает статистику для выбранного ряда, но не определяет
    источник или достоверность данных: это указывает интерфейс.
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

        metric = row.get("metric")
        # Индексы Google Trends и синтетический индекс имеют шкалу 0–100.
        # Другие публичные метрики (например, просмотры страниц) могут быть выше.
        is_relative_index = metric in (METRIC, DEMO_METRIC) or metric is None
        in_range = value >= 0 and (value <= 100 or not is_relative_index)
        if isfinite(value) and in_range and observed_at:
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
