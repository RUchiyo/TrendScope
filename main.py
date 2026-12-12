import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import get_connection

from analytics import calculate_price_statistics
from popularity import (
    calculate_popularity_summary,
    get_popularity_history,
    get_popularity_items,
    get_popularity_sources,
)


st.set_page_config(
    page_title="TrendScope",
    page_icon="📊",
    layout="wide",
)

# Единая тёмная тема графиков Plotly.
px.defaults.template = "plotly_dark"

# Визуальное оформление TrendScope.
st.markdown(
    """
    <style>
    :root {
        --ts-bg: #0B0E17;
        --ts-panel: #141A29;
        --ts-line: rgba(166, 179, 211, 0.13);
        --ts-text: #E8ECF7;
        --ts-muted: #929DB5;
        --ts-accent: #9B8CFF;
        --ts-teal: #54D6C5;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(93, 78, 184, 0.18), transparent 34%),
            radial-gradient(ellipse at 92% 12%, rgba(32, 139, 142, 0.10), transparent 28%),
            var(--ts-bg);
        color: var(--ts-text);
    }
    [data-testid="stAppViewContainer"] { background: transparent; }
    [data-testid="stHeader"] {
        background: rgba(11, 14, 23, 0.72);
        border-bottom: 1px solid var(--ts-line);
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1440px;
        padding-top: 2.1rem;
        padding-bottom: 4rem;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111727 0%, #0D1220 100%);
        border-right: 1px solid var(--ts-line);
    }
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top: 1.35rem; }
    [data-testid="stSidebar"] hr { border-color: var(--ts-line); }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: var(--ts-muted);
        font-size: 0.76rem;
        font-weight: 650;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: 0.45rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 11px;
        padding: 0.58rem 0.75rem;
        transition: background 120ms ease, border-color 120ms ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(155, 140, 255, 0.08);
        border-color: var(--ts-line);
    }
    h1, h2, h3 { color: var(--ts-text); letter-spacing: -0.035em; }
    h1 { font-weight: 760; }
    h2, h3 { font-weight: 690; }
    p, li { color: #C7CEE0; }
    [data-testid="stCaptionContainer"] { color: var(--ts-muted); }

    .sidebar-brand { display:flex; align-items:center; gap:0.8rem; padding:0.25rem 0.15rem 1.15rem; }
    .brand-symbol {
        display:grid; place-items:center; width:42px; height:42px; border-radius:13px;
        color:#FFFFFF; font-size:0.95rem; font-weight:850; letter-spacing:-0.06em;
        background:linear-gradient(135deg,#8B7BFF,#4D9FE7);
        box-shadow:0 8px 24px rgba(105,94,219,0.28);
    }
    .brand-name { color:var(--ts-text); font-size:1.12rem; font-weight:780; letter-spacing:-0.035em; line-height:1.2; }
    .brand-caption { color:var(--ts-muted); font-size:0.61rem; font-weight:700; letter-spacing:0.15em; margin-top:0.18rem; }

    .app-topbar {
        display:flex; justify-content:space-between; align-items:center; gap:1rem;
        padding:0 0 1.1rem; margin-bottom:1.55rem; border-bottom:1px solid var(--ts-line);
    }
    .topbar-kicker { color:#B1A8FF; font-size:0.66rem; font-weight:800; letter-spacing:0.16em; }
    .topbar-subtitle { color:var(--ts-muted); font-size:0.8rem; margin-top:0.28rem; }
    .topbar-pill {
        display:inline-flex; align-items:center; gap:0.5rem; padding:0.42rem 0.72rem;
        border:1px solid rgba(84,214,197,0.20); border-radius:999px;
        background:rgba(84,214,197,0.07); color:#A1E9DF; font-size:0.65rem;
        font-weight:750; letter-spacing:0.09em; white-space:nowrap;
    }
    .status-indicator {
        width:7px; height:7px; border-radius:50%; background:var(--ts-teal);
        box-shadow:0 0 10px rgba(84,214,197,0.75);
    }
    .hero-panel {
        overflow:hidden; padding:2.2rem 2.25rem; margin:0.2rem 0 1.5rem;
        border:1px solid rgba(155,140,255,0.20); border-radius:22px;
        background:
            radial-gradient(ellipse at 90% 5%, rgba(84,214,197,0.14), transparent 33%),
            linear-gradient(115deg, rgba(47,43,91,0.72), rgba(20,26,41,0.96) 58%);
        box-shadow:0 18px 55px rgba(0,0,0,0.20);
    }
    .hero-label { color:#BDB5FF; font-size:0.68rem; font-weight:800; letter-spacing:0.15em; text-transform:uppercase; }
    .hero-panel h1 {
        color:#F3F4FF; font-size:clamp(2rem,4vw,3.1rem); font-weight:820;
        line-height:1.08; letter-spacing:-0.055em; margin:0.8rem 0 0.7rem;
    }
    .hero-panel p { color:#C2C9DD; font-size:1rem; line-height:1.65; max-width:710px; margin:0; }
    .hero-tags { display:flex; flex-wrap:wrap; gap:0.55rem; margin-top:1.3rem; }
    .hero-tags span {
        color:#DCD8FF; border:1px solid rgba(186,177,255,0.20);
        background:rgba(155,140,255,0.09); border-radius:999px;
        padding:0.35rem 0.7rem; font-size:0.72rem; font-weight:650;
    }
    .page-eyebrow { color:#B1A8FF; font-size:0.67rem; font-weight:800; letter-spacing:0.16em; margin-bottom:0.45rem; }

    [data-testid="stMetric"] {
        background:linear-gradient(145deg,rgba(26,34,53,0.96),rgba(18,24,39,0.96));
        border:1px solid var(--ts-line); border-radius:16px; padding:1.05rem 1.15rem;
        min-height:112px; box-shadow:0 10px 28px rgba(0,0,0,0.12);
    }
    [data-testid="stMetricLabel"] { color:var(--ts-muted); font-size:0.78rem; font-weight:650; }
    [data-testid="stMetricValue"] { color:#F0F1FF; font-size:1.85rem; font-weight:780; letter-spacing:-0.04em; }
    [data-testid="stMetricDelta"] { font-size:0.78rem; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background:rgba(20,26,41,0.78); border:1px solid var(--ts-line);
        border-radius:17px; padding:0.35rem;
    }
    [data-testid="stAlert"] { border-radius:14px; border:1px solid var(--ts-line); background:rgba(23,31,49,0.88); }
    [data-testid="stDataFrame"] { border:1px solid var(--ts-line); border-radius:14px; overflow:hidden; }
    [data-testid="stPlotlyChart"] {
        border:1px solid var(--ts-line); border-radius:16px;
        padding:0.55rem 0.65rem 0.15rem; background:rgba(16,22,36,0.62);
    }
    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input {
        background-color:#151D2E; border-color:rgba(166,179,211,0.18); border-radius:11px;
    }
    .stButton button, [data-testid="stDownloadButton"] button {
        border-radius:11px; border:1px solid rgba(155,140,255,0.30);
        background:linear-gradient(135deg,#6F62D9,#4A78B9); color:white; font-weight:700;
    }
    .stButton button:hover, [data-testid="stDownloadButton"] button:hover {
        border-color:rgba(155,140,255,0.65); color:white; filter:brightness(1.08);
    }
    hr { border-color:var(--ts-line); margin:1.4rem 0; }
    @media (max-width:700px) {
        [data-testid="stMainBlockContainer"] { padding:1.2rem 1rem 2.5rem; }
        .hero-panel { padding:1.45rem 1.25rem; }
        .app-topbar { align-items:flex-start; }
        .topbar-pill { font-size:0.58rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)



def fetch_all(query, params=()):
    """Получает записи из SQLite и закрывает соединение."""
    connection = get_connection()

    try:
        return [
            dict(row)
            for row in connection.execute(query, params).fetchall()
        ]
    finally:
        connection.close()


def get_counts():
    """Получает основные показатели базы."""
    tables = [
        "tracked_items",
        "products",
        "offers",
        "price_observations",
        "popularity_observations",
    ]

    result = {}

    for table in tables:
        rows = fetch_all(f"SELECT COUNT(*) AS total FROM {table}")
        result[table] = rows[0]["total"]

    return result


def get_products():
    """Получает каталог и актуальные цены предложений."""

    query = """
        SELECT
            ti.name AS item_name,
            ti.category,
            p.id AS product_id,
            p.name AS product_name,
            p.series,
            p.description,

            COUNT(DISTINCT o.id) AS offers_count,
            COUNT(DISTINCT lp.offer_id) AS priced_offers,

            MIN(lp.price) AS min_price,
            MAX(lp.price) AS max_price,
            AVG(lp.price) AS avg_price

        FROM products p

        JOIN tracked_items ti
            ON ti.id = p.tracked_item_id

        LEFT JOIN offers o
            ON o.product_id = p.id
            AND o.is_active = 1

        LEFT JOIN price_observations lp
            ON lp.id = (
                SELECT po.id
                FROM price_observations po
                WHERE po.offer_id = o.id
                ORDER BY po.observed_at DESC, po.id DESC
                LIMIT 1
            )

        GROUP BY p.id
        ORDER BY ti.name, p.name
    """

    return fetch_all(query)


def get_offers(product_id):
    """Получает предложения продавцов для выбранной модели."""

    query = """
        SELECT
            o.id AS offer_id,
            o.seller,
            o.variant,
            s.name AS source_name,
            lp.price AS current_price,
            lp.observed_at AS price_date

        FROM offers o

        JOIN sources s
            ON s.id = o.source_id

        LEFT JOIN price_observations lp
            ON lp.id = (
                SELECT po.id
                FROM price_observations po
                WHERE po.offer_id = o.id
                ORDER BY po.observed_at DESC, po.id DESC
                LIMIT 1
            )

        WHERE o.product_id = ?
            AND o.is_active = 1

        ORDER BY o.seller
    """

    return fetch_all(query, (product_id,))


def get_price_history(product_id):
    """Получает историю цен конкретной модели."""

    query = """
        SELECT
            po.id,
            po.offer_id,
            po.price,
            po.observed_at,
            o.seller,
            o.variant

        FROM price_observations po

        JOIN offers o
            ON o.id = po.offer_id

        WHERE o.product_id = ?

        ORDER BY po.observed_at, po.id
    """

    return fetch_all(query, (product_id,))


def format_price(value):
    if value is None:
        return "—"

    return f"{value:,.0f} ₽".replace(",", " ")


def show_product_details(product):
    """Показывает предложения продавцов и историю цен."""

    st.subheader(product["product_name"])
    st.caption(
        f"{product['item_name']} · Серия: {product['series'] or 'Не указана'}"
    )

    if product["description"]:
        st.write(product["description"])

    offers = get_offers(product["product_id"])

    st.markdown("#### Предложения продавцов")

    if offers:
        offer_rows = []

        for offer in offers:
            current_price = offer["current_price"]

            try:
                numeric_price = (
                    float(current_price)
                    if current_price is not None
                    else None
                )
            except (TypeError, ValueError):
                numeric_price = None

            offer_rows.append({
                "Продавец": offer["seller"] or "Не указан",
                "Вариант": offer["variant"] or "Не указан",
                "Источник": offer["source_name"] or "Не указан",
                "Цена": current_price,
                "Числовая цена": numeric_price,
                "Дата наблюдения": offer["price_date"] or "Нет данных",
            })

        # Фильтр по варианту товара
        variants = sorted({
            row["Вариант"] for row in offer_rows
        })

        col1, col2 = st.columns(2)

        with col1:
            selected_variant = st.selectbox(
                "Вариант товара",
                ["Все варианты"] + variants,
                key=f"variant_{product['product_id']}",
            )

        with col2:
            sort_option = st.selectbox(
                "Сортировка по цене",
                [
                    "Без сортировки",
                    "Сначала дешёвые",
                    "Сначала дорогие",
                ],
                key=f"sort_{product['product_id']}",
            )

        # Фильтр по диапазону цен
        prices = [
            row["Числовая цена"]
            for row in offer_rows
            if row["Числовая цена"] is not None
        ]

        price_range = None

        if prices and min(prices) < max(prices):
            min_price = int(min(prices))
            max_price = int(max(prices))

            price_range = st.slider(
                "Диапазон цены, ₽",
                min_value=min_price,
                max_value=max_price,
                value=(min_price, max_price),
                step=1,
                key=f"price_{product['product_id']}",
            )

        # Применение фильтров
        filtered_offers = []

        for row in offer_rows:
            if (
                selected_variant != "Все варианты"
                and row["Вариант"] != selected_variant
            ):
                continue

            price = row["Числовая цена"]

            if price_range is not None:
                if price is None:
                    continue

                if not (price_range[0] <= price <= price_range[1]):
                    continue

            filtered_offers.append(row)

        # Сортировка
        if sort_option == "Сначала дешёвые":
            filtered_offers.sort(
                key=lambda row: (
                    row["Числовая цена"] is None,
                    row["Числовая цена"] or 0,
                )
            )

        elif sort_option == "Сначала дорогие":
            filtered_offers.sort(
                key=lambda row: (
                    row["Числовая цена"] is None,
                    -(row["Числовая цена"] or 0),
                )
            )

        st.caption(
            f"Показано предложений: {len(filtered_offers)} "
            f"из {len(offer_rows)}"
        )

        # Отображение таблицы
        display_rows = []

        for row in filtered_offers:
            display_rows.append({
                "Продавец": row["Продавец"],
                "Вариант": row["Вариант"],
                "Источник": row["Источник"],
                "Последняя цена": format_price(row["Цена"]),
                "Дата наблюдения": row["Дата наблюдения"],
            })

        if display_rows:
            st.dataframe(
                pd.DataFrame(display_rows),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("По выбранным фильтрам предложений нет.")

    else:
        st.info("Для этой модели пока нет предложений.")

    # Загружаем историю цен
    history = get_price_history(product["product_id"])

    st.markdown("#### История цен")

    if history:
        df = pd.DataFrame(history)

        fig = px.line(
            df,
            x="observed_at",
            y="price",
            color="seller",
            line_group="offer_id",
            markers=True,
            hover_data=["variant", "seller"],
            labels={
                "observed_at": "Дата наблюдения",
                "price": "Цена, ₽",
                "seller": "Продавец",
                "variant": "Вариант",
            },
            title="Изменение наблюдаемых цен",
        )

        fig.update_layout(legend_title_text="Продавец")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("История цен пока отсутствует.")


# Заголовок и навигация

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="brand-symbol">TS</div>
        <div>
            <div class="brand-name">TrendScope</div>
            <div class="brand-caption">MARKET INSIGHTS</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Навигация",
    ["Главная", "Каталог", "Аналитика"],
)

st.sidebar.divider()
st.sidebar.caption("Первая версия проекта")


# Загружаем данные из базы

try:
    counts = get_counts()
    products = get_products()

except sqlite3.Error as error:
    st.error(f"Ошибка при работе с базой данных: {error}")
    st.stop()


st.markdown(
    """
    <div class="app-topbar">
        <div>
            <div class="topbar-kicker">TRENDSCOPE / АНАЛИТИЧЕСКАЯ СРЕДА</div>
            <div class="topbar-subtitle">Мониторинг товарных интересов и рыночных предложений</div>
        </div>
        <div class="topbar-pill"><span class="status-indicator"></span> СИСТЕМА ГОТОВА</div>
    </div>
    """,
    unsafe_allow_html=True,
)


if page == "Главная":

    st.markdown(
        """
        <section class="hero-panel">
            <div class="hero-label">Consumer trends · Market overview</div>
            <h1>Понимайте, что<br>становится популярным</h1>
            <p>
                TrendScope объединяет динамику поискового интереса и анализ
                товарных предложений, помогая изучать потребительские тенденции
                на основе наблюдаемых данных.
            </p>
            <div class="hero-tags">
                <span>Поисковый интерес</span>
                <span>Каталог товаров</span>
                <span>Анализ цен</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.warning(
        "Цены и предложения в текущем каталоге — демонстрационные данные. "
        "Они не являются актуальными рыночными предложениями. "
        "Поисковый интерес ниже загружен из выгрузки Google Trends."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Моделей товаров", counts["products"])
    col2.metric("Демо-предложений", counts["offers"])
    col3.metric("Демо-наблюдений цен", counts["price_observations"])
    col4.metric("Наблюдений поискового интереса", counts["popularity_observations"])

    st.divider()

    st.subheader("Каталог товаров")

    if products:
        for product in products:
            with st.container(border=True):
                st.markdown(
                    f"### {product['item_name']} — {product['product_name']}"
                )

                st.write(f"Серия: {product['series'] or 'Не указана'}")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Предложений",
                    product["offers_count"],
                )

                col2.metric(
                    "Минимальная цена",
                    format_price(product["min_price"]),
                )

                col3.metric(
                    "Максимальная цена",
                    format_price(product["max_price"]),
                )
    else:
        st.info("Каталог пока пуст.")


elif page == "Каталог":

    st.markdown('<div class="page-eyebrow">КАТАЛОГ / КОЛЛЕКЦИОННЫЕ ТОВАРЫ</div>', unsafe_allow_html=True)
    st.title("Каталог товаров")
    st.caption("Находите модели, изучайте варианты и сравнивайте предложения.")

    search = st.text_input("Поиск товара или серии")

    series_options = sorted({
        p["series"]
        for p in products
        if p["series"]
    })

    selected_series = st.selectbox(
        "Серия",
        ["Все серии"] + series_options,
    )

    filtered = [
        p for p in products
        if (
            search.lower() in (
                p["item_name"] + " " +
                p["product_name"] + " " +
                (p["series"] or "")
            ).lower()
        )
        and (
            selected_series == "Все серии"
            or p["series"] == selected_series
        )
    ]

    st.write(f"Найдено моделей: {len(filtered)}")

    if filtered:
        display_rows = []

        for product in filtered:
            display_rows.append({
                "Категория": product["item_name"],
                "Модель": product["product_name"],
                "Серия": product["series"],
                "Предложений": product["offers_count"],
                "Минимальная цена": format_price(product["min_price"]),
                "Максимальная цена": format_price(product["max_price"]),
            })

        st.dataframe(
            pd.DataFrame(display_rows),
            use_container_width=True,
            hide_index=True,
        )

        st.divider()
        st.subheader("Карточка модели")

        selected_id = st.selectbox(
            "Выберите модель",
            options=[p["product_id"] for p in filtered],
            format_func=lambda product_id: next(
                p["product_name"]
                for p in filtered
                if p["product_id"] == product_id
            ),
        )

        selected_product = next(
            p for p in filtered
            if p["product_id"] == selected_id
        )

        show_product_details(selected_product)

    else:
        st.warning("По заданным условиям ничего не найдено.")


elif page == "Аналитика":

    st.markdown('<div class="page-eyebrow">ОБЗОР / ДАННЫЕ И ПОКАЗАТЕЛИ</div>', unsafe_allow_html=True)
    st.title("Аналитика")
    st.caption("Изучайте историю цен и динамику поискового интереса отдельно друг от друга.")

    if products:
        selected_id = st.selectbox(
            "Выберите модель для анализа цен",
            options=[p["product_id"] for p in products],
            format_func=lambda product_id: next(
                p["product_name"]
                for p in products
                if p["product_id"] == product_id
            ),
        )

        offers = get_offers(selected_id)
        current_prices = [
            offer["current_price"]
            for offer in offers
            if offer["current_price"] is not None
        ]

        st.subheader("Статистика последних наблюдений цен")
        price_stats = calculate_price_statistics(current_prices)

        if price_stats:
            col1, col2, col3 = st.columns(3)
            col1.metric("Средняя цена", format_price(price_stats["mean"]))
            col2.metric("Медианная цена", format_price(price_stats["median"]))
            col3.metric("Минимальная цена", format_price(price_stats["min"]))

            col4, col5, col6 = st.columns(3)
            col4.metric("Максимальная цена", format_price(price_stats["max"]))
            col5.metric("Дисперсия", f'{price_stats["variance"]:,.2f}')
            col6.metric("Стандартное отклонение", format_price(price_stats["std_dev"]))

            st.caption(
                f'Статистика рассчитана по {price_stats["count"]} последним '
                "ценам активных предложений. В текущей сборке это демонстрационные данные."
            )
        else:
            st.info("Недостаточно данных для расчёта ценовой статистики.")

        st.divider()
        history = get_price_history(selected_id)
        st.subheader("История цен")

        if history:
            price_df = pd.DataFrame(history)
            price_fig = px.line(
                price_df,
                x="observed_at",
                y="price",
                color="seller",
                line_group="offer_id",
                markers=True,
                hover_data=["variant", "seller"],
                labels={
                    "observed_at": "Дата наблюдения",
                    "price": "Цена, ₽",
                    "seller": "Продавец",
                    "variant": "Вариант",
                },
                title="Изменение наблюдаемых цен",
            )
            st.plotly_chart(price_fig, use_container_width=True)
        else:
            st.info("История цен пока отсутствует.")
    else:
        st.info("В каталоге пока нет моделей для анализа цен.")

    st.divider()
    st.subheader("Анализ поискового интереса")

    popularity_sources = get_popularity_sources()

    if not popularity_sources:
        st.info("Наблюдения поискового интереса пока отсутствуют.")
    else:
        source_ids = [source["id"] for source in popularity_sources]
        selected_source_id = st.selectbox(
            "Набор данных",
            options=source_ids,
            format_func=lambda source_id: next(
                source["name"]
                for source in popularity_sources
                if source["id"] == source_id
            ),
            key="popularity_source",
        )

        selected_source = next(
            source for source in popularity_sources
            if source["id"] == selected_source_id
        )
        popularity_items = get_popularity_items(selected_source_id)
        popularity_history = get_popularity_history(selected_source_id)

        st.caption(
            f'Период: {selected_source["first_date"]} — '
            f'{selected_source["last_date"]}. '
            f'Наблюдений в наборе: {selected_source["observations_count"]}.'
        )

        if popularity_items and popularity_history:
            popularity_df = pd.DataFrame(popularity_history)
            popularity_df["observed_at"] = pd.to_datetime(
                popularity_df["observed_at"]
            )

            st.markdown("#### Сравнение поискового интереса")
            comparison_fig = px.line(
                popularity_df,
                x="observed_at",
                y="value",
                color="item_name",
                labels={
                    "observed_at": "Дата",
                    "value": "Относительный индекс",
                    "item_name": "Товар",
                },
                title="Изменение поискового интереса по товарам",
            )
            comparison_fig.update_yaxes(
                range=[0, 100],
                title="Индекс Google Trends (0–100)",
            )
            comparison_fig.update_layout(
                hovermode="x unified",
                legend_title_text="Товар",
            )
            st.plotly_chart(comparison_fig, use_container_width=True)

            st.markdown("#### Детальный анализ товара")
            selected_item_id = st.selectbox(
                "Выберите товар",
                options=[item["id"] for item in popularity_items],
                format_func=lambda item_id: next(
                    item["name"]
                    for item in popularity_items
                    if item["id"] == item_id
                ),
                key="popularity_item",
            )

            selected_item = next(
                item for item in popularity_items
                if item["id"] == selected_item_id
            )
            item_df = popularity_df[
                popularity_df["tracked_item_id"] == selected_item_id
            ].sort_values("observed_at")

            summary = calculate_popularity_summary(
                item_df[["value", "observed_at"]].to_dict("records"),
                recent_periods=13,
            )

            if summary:
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Средний индекс за весь период", f'{summary["average"]:.2f}')
                col2.metric("Максимальный индекс", f'{summary["maximum"]:.0f}')
                col3.metric("Средний индекс за последние 13 недель", f'{summary["recent_average"]:.2f}')

                if summary["comparison_available"]:
                    delta = summary["difference"]
                    delta_label = (
                        "Процентное изменение не определено (предыдущий индекс равен 0)"
                        if summary["percentage_change"] is None
                        else f'{summary["percentage_change"]:+.1f}%'
                    )
                    col4.metric(
                        "Изменение к предыдущим 13 неделям, пункты",
                        f'{summary["difference"]:+.2f}',
                        delta=delta_label,
                        delta_color="normal" if summary["percentage_change"] is not None else "off",
                    )
                else:
                    col4.metric(
                        "Сравнение с предыдущими 13 неделями",
                        "Недостаточно данных",
                    )

                st.caption(
                    f'Максимум зафиксирован {summary["peak_date"]}. '
                    f'Последнее наблюдение: {summary["last_date"]}. '
                    "Сравниваются последние 13 недель с предыдущими 13 неделями."
                )

                item_fig = px.line(
                    item_df,
                    x="observed_at",
                    y="value",
                    markers=True,
                    labels={
                        "observed_at": "Дата",
                        "value": "Относительный индекс",
                    },
                    title=f'История поискового интереса: {selected_item["name"]}',
                )
                item_fig.update_yaxes(
                    range=[0, 100],
                    title="Индекс Google Trends (0–100)",
                )
                st.plotly_chart(item_fig, use_container_width=True)

            st.info(
                "Индекс Google Trends показывает относительный интерес "
                "к поисковому запросу в пределах выбранной выгрузки. "
                "Он не является количеством запросов, продаж или покупок. "
                "Сравнение разных выгрузок допустимо только при совпадающих "
                "настройках региона, периода и набора запросов."
            )
        else:
            st.info("В выбранном наборе нет доступных наблюдений для анализа.")
