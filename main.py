import sqlite3
from math import ceil
from pathlib import Path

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
        --ts-bg: #0D121A;
        --ts-panel: #151E2A;
        --ts-panel-raised: #1A2634;
        --ts-line: rgba(170, 190, 205, 0.13);
        --ts-text: #E8EEF2;
        --ts-muted: #9AAAB5;
        --ts-accent: #55C8B8;
        --ts-accent-soft: rgba(85, 200, 184, 0.12);
        --ts-violet: #8F8CE8;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 10% 0%, rgba(68, 148, 143, 0.12), transparent 34%),
            radial-gradient(ellipse at 92% 8%, rgba(82, 121, 158, 0.09), transparent 28%),
            var(--ts-bg);
        color: var(--ts-text);
    }
    [data-testid="stAppViewContainer"] { background: transparent; }

    /* Верхняя системная область — цельная, без прозрачной полосы. */
    [data-testid="stHeader"] {
        background: #0D121A !important;
        border-bottom: 0 !important;
    }
    [data-testid="stToolbar"] { right: 1rem; }

    [data-testid="stMainBlockContainer"] {
        max-width: 1380px;
        padding-top: 1.6rem;
        padding-bottom: 3.5rem;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #121C27 0%, #0F1721 100%);
        border-right: 1px solid var(--ts-line);
    }
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top: 1.25rem; }
    [data-testid="stSidebar"] hr { border-color: var(--ts-line); }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: var(--ts-muted);
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: 0.38rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 10px;
        padding: 0.56rem 0.72rem;
        transition: background 120ms ease, border-color 120ms ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: var(--ts-accent-soft);
        border-color: var(--ts-line);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"] {
        background: rgba(85, 200, 184, 0.13);
        border-color: rgba(85, 200, 184, 0.22);
    }

    h1, h2, h3 { color: var(--ts-text); letter-spacing: -0.03em; }
    h1 { font-weight: 760; }
    h2, h3 { font-weight: 680; }
    p, li { color: #C9D3DA; }
    [data-testid="stCaptionContainer"] { color: var(--ts-muted); }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.2rem 0.15rem 1rem;
    }
    .brand-symbol {
        display: grid;
        place-items: center;
        width: 40px;
        height: 40px;
        border-radius: 12px;
        color: #071B1C;
        font-size: 0.92rem;
        font-weight: 850;
        letter-spacing: -0.06em;
        background: linear-gradient(135deg, #72D8C8, #4FAEBA);
        box-shadow: 0 7px 20px rgba(65, 180, 170, 0.18);
    }
    .brand-name {
        color: var(--ts-text);
        font-size: 1.1rem;
        font-weight: 780;
        letter-spacing: -0.035em;
        line-height: 1.2;
    }
    .brand-caption {
        color: var(--ts-muted);
        font-size: 0.59rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        margin-top: 0.18rem;
    }

    .hero-panel {
        overflow: hidden;
        padding: 2rem 2.1rem;
        margin: 0.1rem 0 1.35rem;
        border: 1px solid rgba(85, 200, 184, 0.18);
        border-radius: 19px;
        background:
            radial-gradient(ellipse at 88% 0%, rgba(85, 200, 184, 0.13), transparent 36%),
            linear-gradient(120deg, #1B2A35, #17212D 65%, #17232D);
        box-shadow: 0 16px 42px rgba(0, 0, 0, 0.16);
    }
    .hero-label {
        color: #7BD8CB;
        font-size: 0.66rem;
        font-weight: 800;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }
    .hero-panel h1 {
        color: #F0F5F6;
        font-size: clamp(1.9rem, 3.5vw, 2.8rem);
        font-weight: 800;
        line-height: 1.12;
        letter-spacing: -0.05em;
        margin: 0.72rem 0 0.6rem;
    }
    .hero-panel p {
        color: #C5D2D8;
        font-size: 0.98rem;
        line-height: 1.62;
        max-width: 720px;
        margin: 0;
    }
    .hero-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 1.1rem;
    }
    .hero-tags span {
        color: #C8EAE5;
        border: 1px solid rgba(120, 213, 201, 0.16);
        background: rgba(85, 200, 184, 0.08);
        border-radius: 8px;
        padding: 0.32rem 0.62rem;
        font-size: 0.7rem;
        font-weight: 650;
    }
    .page-eyebrow {
        color: #79D6C9;
        font-size: 0.65rem;
        font-weight: 800;
        letter-spacing: 0.15em;
        margin-bottom: 0.4rem;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(27, 39, 52, 0.98), rgba(20, 30, 42, 0.98));
        border: 1px solid var(--ts-line);
        border-radius: 14px;
        padding: 0.95rem 1rem;
        min-height: 105px;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.10);
    }
    [data-testid="stMetricLabel"] {
        color: var(--ts-muted);
        font-size: 0.75rem;
        font-weight: 650;
    }
    [data-testid="stMetricValue"] {
        color: #EDF4F5;
        font-size: 1.8rem;
        font-weight: 760;
        letter-spacing: -0.035em;
    }
    [data-testid="stMetricDelta"] { font-size: 0.76rem; }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(22, 33, 45, 0.78);
        border: 1px solid var(--ts-line);
        border-radius: 15px;
        padding: 0.35rem;
    }
    [data-testid="stAlert"] {
        border-radius: 12px;
        border: 1px solid var(--ts-line);
        background: rgba(24, 36, 48, 0.92);
    }
    [data-testid="stDataFrame"] {
        border: 1px solid var(--ts-line);
        border-radius: 12px;
        overflow: hidden;
    }
    [data-testid="stPlotlyChart"] {
        border: 1px solid var(--ts-line);
        border-radius: 14px;
        padding: 0.45rem 0.55rem 0.1rem;
        background: rgba(17, 27, 38, 0.7);
    }
    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input {
        background-color: #172331;
        border-color: rgba(170, 190, 205, 0.18);
        border-radius: 10px;
        min-height: 2.85rem;
    }
    [data-testid="stTextInput"] input {
        font-size: 1rem;
        padding: 0.72rem 0.9rem;
    }
    [data-testid="stTextInput"] input:focus {
        border-color: #55C8B8;
        box-shadow: 0 0 0 1px rgba(85, 200, 184, 0.28);
    }
    .search-panel {
        padding: 1.05rem 1.1rem 0.6rem;
        border: 1px solid var(--ts-line);
        border-radius: 15px;
        background: rgba(21, 31, 43, 0.82);
        margin: 0.8rem 0 1rem;
    }
    .search-panel-title {
        color: var(--ts-text);
        font-size: 0.94rem;
        font-weight: 720;
        margin-bottom: 0.25rem;
    }
    .search-panel-hint {
        color: var(--ts-muted);
        font-size: 0.77rem;
        margin-bottom: 0.6rem;
    }
    .chart-guide {
        border-left: 3px solid #55C8B8;
        padding: 0.55rem 0.85rem;
        margin: 0.45rem 0 0.85rem;
        color: #B9C9D0;
        background: rgba(85, 200, 184, 0.055);
        border-radius: 0 9px 9px 0;
        font-size: 0.82rem;
        line-height: 1.55;
    }
    [data-testid="stImage"] img {
        border: 1px solid var(--ts-line);
        border-radius: 12px;
        background: #121D28;
    }
    [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        min-height: 2.8rem;
        border-radius: 10px;
        background: #172331;
    }
    .catalog-card-caption {
        color: var(--ts-muted);
        font-size: 0.76rem;
    }
    .stButton button, [data-testid="stDownloadButton"] button {
        border-radius: 9px;
        border: 1px solid rgba(85, 200, 184, 0.26);
        background: linear-gradient(135deg, #267F7C, #286C78);
        color: #F2FBFA;
        font-weight: 700;
    }
    .stButton button:hover, [data-testid="stDownloadButton"] button:hover {
        border-color: rgba(105, 220, 202, 0.52);
        color: white;
        filter: brightness(1.08);
    }
    hr { border-color: var(--ts-line); margin: 1.25rem 0; }

    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] { padding: 1rem 0.9rem 2.2rem; }
        .hero-panel { padding: 1.4rem 1.2rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)



def style_time_series_chart(fig, show_range_slider=False):
    """Единообразно оформляет временной график и его подсказки."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0, 0, 0, 0)",
        plot_bgcolor="rgba(0, 0, 0, 0)",
        font=dict(color="#CBD6DC", size=12),
        hovermode="x unified",
        margin=dict(l=18, r=18, t=55, b=24),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            title_text="",
        ),
    )
    fig.update_xaxes(
        title=None,
        showgrid=False,
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikecolor="#7A929D",
        spikethickness=1,
    )
    fig.update_yaxes(
        gridcolor="rgba(170, 190, 205, 0.12)",
        zerolinecolor="rgba(170, 190, 205, 0.16)",
        title_standoff=10,
    )

    if show_range_slider:
        fig.update_xaxes(
            rangeslider=dict(
                visible=True,
                thickness=0.075,
                bgcolor="#111B26",
                bordercolor="rgba(170, 190, 205, 0.16)",
                borderwidth=1,
            )
        )

    return fig


PRODUCT_IMAGE_SLUGS = {
    "Labubu": "labubu",
    "Pop It": "pop-it",
    "Spinner": "spinner",
    "Sonny Angel": "sonny-angel",
    "Smiski": "smiski",
    "Sylvanian Families": "sylvanian",
    "Jellycat": "jellycat",
    "Hot Wheels": "hot-wheels",
    "Matchbox": "matchbox",
    "Beyblade X": "beyblade-x",
    "Коллекционные роботы": "robots",
    "Фэнтезийные драконы": "dragons",
    "Пиратские миниатюры": "pirates",
    "Коллекционные кошки": "cats",
    "Коллекционные собаки": "dogs",
    "Коллекционные мишки": "teddy",
    "Фигурки blind box": "blind-box",
    "Фигурки супергероев": "superheroes",
    "Gundam": "gundam",
    "Динозавры": "dinosaurs",
    "Инопланетные фигурки": "aliens",
    "Фигурки-грибочки": "mushrooms",
    "Игрушки-акулы": "sharks",
    "Модели поездов": "trains",
    "Игрушечные скутеры": "scooters",
    "Конструкторы": "building-blocks",
    "Кукольные домики": "dollhouses",
    "Squishy-пельмени": "squishy-dumplings",
    "Гоночные машинки": "racing-cars",
}


def get_product_image(item_name):
    """Возвращает путь к иллюстрации товарной темы, если файл доступен."""
    slug = PRODUCT_IMAGE_SLUGS.get(item_name)
    if not slug:
        return None

    image_path = Path(__file__).resolve().parent / "assets" / "products" / f"{slug}.svg"
    return image_path if image_path.exists() else None


def render_product_image(item_name):
    """Показывает локальную SVG-иллюстрацию товара."""
    image_path = get_product_image(item_name)
    if image_path is None:
        st.caption("Иллюстрация пока не добавлена")
        return

    svg_content = image_path.read_text(encoding="utf-8")
    st.image(
        svg_content,
        width="stretch",
        alt="Иллюстративное изображение товара",
    )


def select_catalog_product(product_id):
    """Выбирает товар из карточки каталога."""
    st.session_state["catalog_selected_product"] = product_id


def filter_chart_period(dataframe, key_prefix):
    """Фильтрует временной ряд по понятным готовым периодам или датам."""
    if dataframe.empty:
        return dataframe

    first_date = dataframe["observed_at"].min().date()
    last_date = dataframe["observed_at"].max().date()

    period = st.radio(
        "Период графика",
        [
            "Весь период",
            "Последние 12 месяцев",
            "Последние 6 месяцев",
            "Последние 3 месяца",
            "Выбрать даты",
        ],
        horizontal=True,
        key=f"{key_prefix}_period",
    )

    if period == "Весь период":
        return dataframe.copy()

    if period == "Выбрать даты":
        date_range = st.date_input(
            "Показывать с — по",
            value=(first_date, last_date),
            min_value=first_date,
            max_value=last_date,
            key=f"{key_prefix}_dates",
        )
        if not isinstance(date_range, tuple) or len(date_range) != 2:
            st.caption("Выберите начальную и конечную дату.")
            return dataframe.copy()

        start_date, end_date = date_range
    else:
        month_count = {
            "Последние 12 месяцев": 12,
            "Последние 6 месяцев": 6,
            "Последние 3 месяца": 3,
        }[period]
        end_date = last_date
        start_date = (
            pd.Timestamp(last_date) - pd.DateOffset(months=month_count)
        ).date()

    selected = dataframe[
        (dataframe["observed_at"].dt.date >= start_date)
        & (dataframe["observed_at"].dt.date <= end_date)
    ].copy()

    if selected.empty:
        st.warning("За выбранный период наблюдений нет.")
        return dataframe.copy()

    st.caption(
        f"На графике показан период {start_date:%d.%m.%Y} — "
        f"{end_date:%d.%m.%Y}. Для возврата ко всей истории выберите "
        "«Весь период»."
    )
    return selected


def chart_reset_button(reset_state_key, button_key):
    """Создаёт явную кнопку, которая пересоздаёт график без старого zoom."""
    if reset_state_key not in st.session_state:
        st.session_state[reset_state_key] = 0

    if st.button("↺ Сбросить приближение", key=button_key):
        st.session_state[reset_state_key] += 1
        st.rerun()

    return st.session_state[reset_state_key]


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

    image_path = get_product_image(product["item_name"])
    image_col, info_col = st.columns([1, 3])

    with image_col:
        if image_path:
            render_product_image(product["item_name"])
            st.caption("Иллюстрация товара")
        else:
            st.caption("Изображение пока не добавлено")

    with info_col:
        st.subheader(product["product_name"])
        st.caption(
            f"{product['item_name']} · Серия: {product['series'] or 'Не указана'}"
        )
        if product["description"]:
            st.write(product["description"])
        st.info(
            "Цены и предложения в этой версии демонстрационные. "
            "Они используются для показа функций сравнения."
        )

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

        fig.update_layout(
            legend_title_text="Продавец",
            dragmode="pan",
            height=390,
        )
        style_time_series_chart(fig, show_range_slider=False)
        product_reset_key = f"product_price_reset_{product['product_id']}"
        product_reset_count = chart_reset_button(
            product_reset_key,
            f"reset_product_price_{product['product_id']}",
        )
        st.plotly_chart(
            fig,
            use_container_width=True,
            key=f"product_price_chart_{product['product_id']}_{product_reset_count}",
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "modeBarButtonsToRemove": ["zoom2d", "select2d", "lasso2d"],
                    "scrollZoom": True,
                    "doubleClick": "reset",
            },
        )
        st.caption(
            "Перемещение: зажмите левую кнопку мыши и перетаскивайте график. "
            "Масштаб: колесо мыши или кнопки «+» и «−» на панели графика. "
            "Сброс масштаба — кнопка выше."
        )
    else:
        st.info("История цен пока отсутствует.")


# Заголовок и навигация

# Состояние навигации нужно для переходов с главной страницы.
if "page_navigation" not in st.session_state:
    st.session_state["page_navigation"] = "Обзор"


def navigate_to(page_name):
    st.session_state["page_navigation"] = page_name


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
    "Разделы",
    ["Обзор", "Каталог", "Аналитика"],
    key="page_navigation",
)

st.sidebar.caption(
    "Обзор — краткая сводка проекта. "
    "Каталог — поиск моделей и сравнение предложений. "
    "Аналитика — история цен и поисковый интерес."
)

st.sidebar.divider()
st.sidebar.caption("TrendScope · первая версия")


# Загружаем данные из базы

try:
    counts = get_counts()
    products = get_products()

except sqlite3.Error as error:
    st.error(f"Ошибка при работе с базой данных: {error}")
    st.stop()


if page == "Обзор":

    st.markdown(
        """
        <section class="hero-panel">
            <div class="hero-label">TrendScope · обзор проекта</div>
            <h1>Интерес к товарам<br>и состояние рыночных предложений</h1>
            <p>
                TrendScope объединяет каталог коллекционных товаров,
                анализ наблюдаемого поискового интереса и сравнение ценовых предложений.
                Источники и демонстрационные данные показаны раздельно.
            </p>
            <div class="hero-tags">
                <span>Каталог товаров</span>
                <span>Google Trends</span>
                <span>История цен</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # На главной показываем только фактическую выгрузку Google Trends.
    # Синтетические графики не смешиваются с реальным поисковым интересом.
    actual_sources = [
        source
        for source in get_popularity_sources()
        if source["metric"] == "interest_index"
    ]
    actual_source = (
        max(actual_sources, key=lambda source: source["observations_count"])
        if actual_sources
        else None
    )

    actual_items = []
    overview_history = pd.DataFrame()
    overview_summaries = []

    if actual_source is not None:
        actual_items = get_popularity_items(
            actual_source["id"],
            metric=actual_source["metric"],
            unit=actual_source["unit"],
        )
        history_rows = get_popularity_history(
            actual_source["id"],
            metric=actual_source["metric"],
            unit=actual_source["unit"],
        )
        if history_rows:
            overview_history = pd.DataFrame(history_rows)
            overview_history["observed_at"] = pd.to_datetime(
                overview_history["observed_at"],
                errors="coerce",
            )
            overview_history = overview_history.dropna(
                subset=["observed_at", "value"]
            )

        for item in actual_items:
            item_rows = [
                row
                for row in history_rows
                if row["tracked_item_id"] == item["id"]
            ]
            summary = calculate_popularity_summary(item_rows)
            if summary is None:
                continue

            difference = summary["difference"]
            if difference is None:
                trend_label = "Недостаточно истории"
            elif difference >= 1:
                trend_label = "Рост"
            elif difference <= -1:
                trend_label = "Снижение"
            else:
                trend_label = "Без заметных изменений"

            overview_summaries.append({
                "Товарная тема": item["name"],
                "Последние 13 нед.": f'{summary["recent_average"]:.1f}',
                "Предыдущие 13 нед.": (
                    f'{summary["previous_average"]:.1f}'
                    if summary["previous_average"] is not None
                    else "—"
                ),
                "Изменение, п.п.": (
                    f'{difference:+.1f}'
                    if difference is not None
                    else "—"
                ),
                "Динамика": trend_label,
                "_sort_value": summary["recent_average"],
            })

    st.subheader("Сводка проекта")

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Моделей в каталоге", counts["products"])
    metric2.metric(
        "Тем поискового интереса",
        len(actual_items),
        help="Количество товарных тем в выбранной фактической выгрузке Google Trends.",
    )
    metric3.metric(
        "Наблюдений Google Trends",
        actual_source["observations_count"] if actual_source else 0,
        help="Недельные значения из фактической выгрузки; демонстрационные ряды сюда не включены.",
    )
    metric4.metric(
        "Предложений · демо",
        counts["offers"],
        help="Условные предложения для демонстрации карточек и сравнения цен, не реальные предложения маркетплейсов.",
    )

    st.caption(
        "В каталоге и аналитике также доступны демонстрационные ценовые наблюдения. "
        "Они нужны для показа возможностей системы и не описывают реальные продажи или цены рынка."
    )

    st.divider()
    st.subheader("Фактический поисковый интерес")

    if actual_source is not None and not overview_history.empty:
        first_date = overview_history["observed_at"].min().date()
        last_date = overview_history["observed_at"].max().date()
        st.caption(
            f'Источник: {actual_source["name"]} · '
            f'период наблюдений: {first_date:%d.%m.%Y} — {last_date:%d.%m.%Y}. '
            "Значения Google Trends — относительный индекс 0–100."
        )

        chart_frame = overview_history.copy()
        chart_start = chart_frame["observed_at"].max() - pd.DateOffset(months=12)
        chart_frame = chart_frame[
            chart_frame["observed_at"] >= chart_start
        ]

        if not chart_frame.empty:
            overview_fig = px.line(
                chart_frame,
                x="observed_at",
                y="value",
                color="item_name",
                markers=False,
                labels={
                    "observed_at": "Дата",
                    "value": "Относительный индекс",
                    "item_name": "Товарная тема",
                },
                title="Динамика поискового интереса за последние 12 месяцев",
                hover_data={"value": ":.1f"},
            )
            overview_fig.update_yaxes(
                range=[0, 100],
                tickmode="linear",
                dtick=25,
                title="Индекс (0–100)",
            )
            overview_fig.update_layout(
                dragmode="pan",
                height=390,
                legend_title_text="Товарная тема",
            )
            style_time_series_chart(overview_fig, show_range_slider=False)
            st.plotly_chart(
                overview_fig,
                use_container_width=True,
                key="overview_google_trends_chart",
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "modeBarButtonsToRemove": ["zoom2d", "select2d", "lasso2d"],
                    "scrollZoom": True,
                    "doubleClick": "reset",
                },
            )
            st.caption(
                "Перемещение — зажмите левую кнопку мыши и перетаскивайте график. "
                "Масштаб — колесо мыши или кнопки «+» и «−» на панели. "
                "Сброс — двойной щелчок или кнопка автосброса на панели."
            )

        if overview_summaries:
            st.markdown("#### Сравнение последних недель")
            st.caption(
                "Среднее за последние 13 недель сравнивается с предыдущими 13 неделями. "
                "Изменение указано в пунктах индекса, а не в процентах продаж."
            )
            overview_summaries.sort(
                key=lambda row: row["_sort_value"],
                reverse=True,
            )
            summary_frame = pd.DataFrame(overview_summaries).drop(
                columns=["_sort_value"]
            )
            st.dataframe(
                summary_frame,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Для выбранной выгрузки пока недостаточно наблюдений для сводки.")
    else:
        st.info(
            "Фактическая выгрузка Google Trends ещё не найдена в базе данных. "
            "Импортируйте CSV через модуль импорта, чтобы здесь появилась динамика."
        )

    st.divider()
    st.subheader("Быстрый переход")

    action_col1, action_col2 = st.columns(2)

    with action_col1:
        with st.container(border=True):
            st.markdown("#### Каталог товаров")
            st.write(
                "Ищите модель по названию или серии, открывайте карточку "
                "и сравнивайте варианты и предложения."
            )
            st.button(
                "Открыть каталог",
                key="home_go_catalog",
                on_click=navigate_to,
                args=("Каталог",),
                use_container_width=True,
            )

    with action_col2:
        with st.container(border=True):
            st.markdown("#### Аналитика")
            st.write(
                "Изучайте историю цен, сравнивайте товарные темы и "
                "переключайтесь между фактической и демонстрационной динамикой."
            )
            st.button(
                "Открыть аналитику",
                key="home_go_analytics",
                on_click=navigate_to,
                args=("Аналитика",),
                use_container_width=True,
            )

    st.divider()
    st.subheader("Примеры моделей в каталоге")
    st.caption(
        f'Всего в каталоге {len(products)} моделей. Ниже показаны первые 8; '
        "полный список, поиск и фильтры доступны в разделе «Каталог»."
    )

    if products:
        display_rows = []
        for product in products[:8]:
            display_rows.append({
                "Товарная тема": product["item_name"],
                "Модель": product["product_name"],
                "Серия": product["series"] or "Не указана",
                "Предложений · демо": product["offers_count"],
                "Диапазон цены · демо": (
                    f'{format_price(product["min_price"])} — '
                    f'{format_price(product["max_price"])}'
                    if product["min_price"] is not None
                    else "Нет данных"
                ),
            })

        st.dataframe(
            pd.DataFrame(display_rows),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Каталог пока пуст.")

elif page == "Каталог":

    st.markdown('<div class="page-eyebrow">ПОИСК / МОДЕЛИ / ПРЕДЛОЖЕНИЯ</div>', unsafe_allow_html=True)
    st.title("Каталог товаров")
    st.caption(
        "Введите название или выберите серию. Откройте карточку товара, "
        "чтобы посмотреть варианты и сравнить демонстрационные предложения."
    )

    series_options = sorted({
        p["series"]
        for p in products
        if p["series"]
    })

    with st.container(border=True):
        st.markdown("#### Поиск по каталогу")
        search_col, series_col = st.columns([2.4, 1])

        with search_col:
            search = st.text_input(
                "Название товара, модели или серии",
                placeholder="Например: Labubu, Sonny Angel, Hot Wheels…",
                key="catalog_search",
                help="Поиск проверяет одновременно название темы, модели и серии.",
            )

        with series_col:
            selected_series = st.selectbox(
                "Серия",
                ["Все серии"] + series_options,
                key="catalog_series",
            )

    search_query = search.strip().casefold()

    filtered = [
        p for p in products
        if search_query in (
            (p["item_name"] or "") + " " +
            (p["product_name"] or "") + " " +
            (p["series"] or "")
        ).casefold()
        and (
            selected_series == "Все серии"
            or p["series"] == selected_series
        )
    ]

    sort_option = st.selectbox(
        "Сортировка",
        [
            "По названию",
            "Больше демонстрационных предложений",
            "Сначала ниже демонстрационная цена",
        ],
        key="catalog_sort",
    )

    if sort_option == "Больше демонстрационных предложений":
        filtered.sort(key=lambda product: product["offers_count"], reverse=True)
    elif sort_option == "Сначала ниже демонстрационная цена":
        filtered.sort(
            key=lambda product: (
                product["min_price"] is None,
                product["min_price"] or float("inf"),
            )
        )
    else:
        filtered.sort(
            key=lambda product: (
                product["item_name"].casefold(),
                product["product_name"].casefold(),
            )
        )

    st.markdown(
        f"**Найдено моделей: {len(filtered)}** из {len(products)} в каталоге."
    )

    page_size = 9
    page_count = max(1, ceil(len(filtered) / page_size))
    filter_signature = (search_query, selected_series, sort_option)

    if st.session_state.get("catalog_filter_signature") != filter_signature:
        st.session_state["catalog_filter_signature"] = filter_signature
        st.session_state["catalog_page"] = 0

    current_page = min(
        st.session_state.get("catalog_page", 0),
        page_count - 1,
    )

    page_col1, page_col2, page_col3 = st.columns([1, 2, 1])
    with page_col1:
        if st.button(
            "← Назад",
            disabled=current_page == 0,
            key="catalog_previous_page",
            use_container_width=True,
        ):
            st.session_state["catalog_page"] = current_page - 1
            st.rerun()

    with page_col2:
        st.markdown(
            f"<div style='text-align:center;padding-top:.45rem;color:#9AAAB5'>"
            f"Страница {current_page + 1} из {page_count} · "
            f"по {page_size} карточек</div>",
            unsafe_allow_html=True,
        )

    with page_col3:
        if st.button(
            "Вперёд →",
            disabled=current_page >= page_count - 1,
            key="catalog_next_page",
            use_container_width=True,
        ):
            st.session_state["catalog_page"] = current_page + 1
            st.rerun()

    visible_products = filtered[
        current_page * page_size:(current_page + 1) * page_size
    ]

    if visible_products:
        st.markdown("### Выберите товар")

        for row_start in range(0, len(visible_products), 3):
            card_columns = st.columns(3)

            for offset, product in enumerate(visible_products[row_start:row_start + 3]):
                with card_columns[offset]:
                    with st.container(border=True):
                        render_product_image(product["item_name"])

                        st.markdown(f"#### {product['product_name']}")
                        st.caption(
                            f"{product['item_name']} · "
                            f"{product['series'] or 'Серия не указана'}"
                        )

                        st.markdown(
                            f"**Предложений · демо:** {product['offers_count']}"
                        )

                        if product["min_price"] is not None:
                            st.caption(
                                f"Демо-цена: {format_price(product['min_price'])} — "
                                f"{format_price(product['max_price'])}"
                            )
                        else:
                            st.caption("Пока нет ценовых наблюдений")

                        st.button(
                            "Открыть карточку",
                            key=f"catalog_open_{product['product_id']}",
                            on_click=select_catalog_product,
                            args=(product["product_id"],),
                            use_container_width=True,
                        )

        st.divider()
        st.subheader("Карточка выбранной модели")

        valid_product_ids = [p["product_id"] for p in filtered]
        if st.session_state.get("catalog_selected_product") not in valid_product_ids:
            st.session_state["catalog_selected_product"] = valid_product_ids[0]

        selected_id = st.selectbox(
            "Модель",
            options=valid_product_ids,
            format_func=lambda product_id: next(
                f'{p["item_name"]} — {p["product_name"]}'
                for p in filtered
                if p["product_id"] == product_id
            ),
            key="catalog_selected_product",
        )

        selected_product = next(
            p for p in filtered
            if p["product_id"] == selected_id
        )
        show_product_details(selected_product)

    else:
        st.warning(
            "По вашему запросу ничего не найдено. Измените название "
            "или сбросьте фильтр по серии."
        )


elif page == "Аналитика":

    st.markdown('<div class="page-eyebrow">ПОКАЗАТЕЛИ / ДИНАМИКА / СРАВНЕНИЕ</div>', unsafe_allow_html=True)
    st.title("Аналитика")
    st.caption("Цены и поисковый интерес показаны отдельно: у этих показателей разные источники и смысл.")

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
            style_time_series_chart(
                price_fig,
                show_range_slider=False,
            )
            price_fig.update_layout(dragmode="pan", height=390)
            price_reset_key = f"analytics_price_reset_{selected_id}"
            price_reset_count = chart_reset_button(
                price_reset_key,
                f"reset_analytics_price_{selected_id}",
            )
            st.plotly_chart(
                price_fig,
                use_container_width=True,
                key=f"analytics_price_chart_{selected_id}_{price_reset_count}",
                config={
                    "displayModeBar": True,
                    "displaylogo": False,
                    "modeBarButtonsToRemove": ["zoom2d", "select2d", "lasso2d"],
                    "scrollZoom": True,
                    "doubleClick": "reset",
                },
            )
            st.caption(
                "Линия показывает цену каждого предложения во времени. "
                "Перемещение — перетаскивание левой кнопкой мыши; масштаб — "
                "колесо или кнопки «+» и «−» на панели. Сброс — кнопка выше."
            )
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
            help="Выбирайте отдельно фактическую выгрузку Google Trends или учебный демонстрационный набор.",
        )

        selected_source = next(
            source for source in popularity_sources
            if source["id"] == selected_source_id
        )
        selected_metric = selected_source["metric"]
        selected_unit = selected_source["unit"]

        popularity_items = get_popularity_items(
            selected_source_id,
            metric=selected_metric,
            unit=selected_unit,
        )
        popularity_history = get_popularity_history(
            selected_source_id,
            metric=selected_metric,
            unit=selected_unit,
        )

        if selected_metric == "illustrative_interest_index":
            st.warning(
                "Демонстрационные графики: значения сгенерированы программно "
                "для показа интерфейса и разных форм динамики. Это не Google "
                "Trends, не реальные замеры и не рейтинг популярности товаров."
            )
        else:
            st.info(
                "Фактическая выгрузка Google Trends. Индекс отражает "
                "относительный поисковый интерес, а не покупки или продажи."
            )

        st.caption(
            f'Период набора: {selected_source["first_date"]} — '
            f'{selected_source["last_date"]}. '
            f'Наблюдений: {selected_source["observations_count"]}. '
            f'Товарных тем: {len(popularity_items)}.'
        )

        if popularity_items and popularity_history:
            popularity_df = pd.DataFrame(popularity_history)
            popularity_df["observed_at"] = pd.to_datetime(
                popularity_df["observed_at"]
            )

            st.markdown("#### Сравнение товарных тем")

            item_names = [item["name"] for item in popularity_items]
            default_names = item_names[:min(4, len(item_names))]

            selected_names = st.multiselect(
                "Какие товары показать на одном графике? (до 5)",
                options=item_names,
                default=default_names,
                max_selections=5,
                key=f"popularity_compare_items_{selected_source_id}",
                help="Для читаемости сравнивайте одновременно не более пяти линий. Любой товар можно открыть отдельно ниже.",
            )

            chart_df = filter_chart_period(
                popularity_df,
                f"popularity_{selected_source_id}",
            )

            st.markdown(
                '<div class="chart-guide"><b>Масштаб и управление:</b> зажмите левую кнопку мыши и выделите прямоугольную область, чтобы приблизить график. Двойной щелчок по графику или кнопка «Сбросить приближение» возвращают исходный масштаб. Период отображения выбирается над графиком.</div>',
                unsafe_allow_html=True,
            )

            if selected_names:
                comparison_df = chart_df[
                    chart_df["item_name"].isin(selected_names)
                ]

                comparison_fig = px.line(
                    comparison_df,
                    x="observed_at",
                    y="value",
                    color="item_name",
                    labels={
                        "observed_at": "Дата",
                        "value": "Относительный индекс",
                        "item_name": "Товарная тема",
                    },
                    title="Динамика поискового интереса",
                )
                comparison_fig.update_yaxes(
                    range=[0, 100],
                    tickmode="linear",
                    dtick=25,
                    title="Индекс (0–100)",
                )
                style_time_series_chart(comparison_fig, show_range_slider=False)
                comparison_fig.update_layout(dragmode="pan")

                compare_reset_key = f"compare_chart_reset_{selected_source_id}"
                compare_reset_count = chart_reset_button(
                    compare_reset_key,
                    f"reset_compare_chart_{selected_source_id}",
                )
                comparison_fig.update_layout(
                    legend_title_text="Товар",
                    height=430,
                )
                st.plotly_chart(
                    comparison_fig,
                    use_container_width=True,
                    key=f"comparison_chart_{selected_source_id}_{compare_reset_count}",
                    config={
                        "displayModeBar": True,
                        "displaylogo": False,
                        "modeBarButtonsToRemove": ["zoom2d", "select2d", "lasso2d"],
                    "scrollZoom": True,
                    "doubleClick": "reset",
                    },
                )
            else:
                st.info("Выберите одну или несколько товарных тем для сравнения.")

            st.divider()
            st.markdown("#### Динамика отдельного товара")

            selected_item_id = st.selectbox(
                "Выберите товарную тему",
                options=[item["id"] for item in popularity_items],
                format_func=lambda item_id: next(
                    item["name"]
                    for item in popularity_items
                    if item["id"] == item_id
                ),
                key=f"popularity_item_{selected_source_id}",
            )

            selected_item = next(
                item for item in popularity_items
                if item["id"] == selected_item_id
            )
            full_item_df = popularity_df[
                popularity_df["tracked_item_id"] == selected_item_id
            ].sort_values("observed_at")
            visible_item_df = chart_df[
                chart_df["tracked_item_id"] == selected_item_id
            ].sort_values("observed_at")

            summary = calculate_popularity_summary(
                full_item_df[["value", "observed_at"]].to_dict("records"),
                recent_periods=13,
            )

            if summary:
                col1, col2, col3, col4 = st.columns(4)
                col1.metric(
                    "Средний индекс за весь период",
                    f'{summary["average"]:.2f}',
                )
                col2.metric(
                    "Максимальный индекс",
                    f'{summary["maximum"]:.0f}',
                )
                col3.metric(
                    "Средний индекс за последние 13 недель",
                    f'{summary["recent_average"]:.2f}',
                )

                if summary["comparison_available"]:
                    delta_label = (
                        "Процент не рассчитывается: предыдущее среднее равно 0"
                        if summary["percentage_change"] is None
                        else f'{summary["percentage_change"]:+.1f}% к предыдущему периоду'
                    )
                    col4.metric(
                        "Изменение среднего индекса",
                        f'{summary["difference"]:+.2f} пункта',
                        delta=delta_label,
                        delta_color=(
                            "normal"
                            if summary["percentage_change"] is not None
                            else "off"
                        ),
                    )
                else:
                    col4.metric(
                        "Сравнение с предыдущими 13 неделями",
                        "Недостаточно данных",
                    )

                st.caption(
                    f'Максимум зафиксирован {summary["peak_date"]}. '
                    f'Последнее наблюдение: {summary["last_date"]}. '
                    "Сводные показатели рассчитаны по всей истории и не "
                    "меняются при приближении графика."
                )

                item_fig = px.line(
                    visible_item_df,
                    x="observed_at",
                    y="value",
                    markers=True,
                    labels={
                        "observed_at": "Дата",
                        "value": "Относительный индекс",
                    },
                    title=f'История: {selected_item["name"]}',
                )
                item_fig.update_yaxes(
                    range=[0, 100],
                    tickmode="linear",
                    dtick=25,
                    title="Индекс (0–100)",
                )

                visible_peak = visible_item_df[
                    visible_item_df["observed_at"]
                    == pd.to_datetime(summary["peak_date"])
                ]
                if not visible_peak.empty:
                    item_fig.add_scatter(
                        x=visible_peak["observed_at"],
                        y=visible_peak["value"],
                        mode="markers+text",
                        text=["Пик"],
                        textposition="top center",
                        marker=dict(
                            color="#E2B66D",
                            size=12,
                            symbol="diamond",
                            line=dict(color="#101820", width=1.5),
                        ),
                        name="Максимум",
                    )

                style_time_series_chart(item_fig, show_range_slider=False)
                item_fig.update_layout(dragmode="pan", height=410)

                detail_reset_key = f"detail_chart_reset_{selected_source_id}_{selected_item_id}"
                detail_reset_count = chart_reset_button(
                    detail_reset_key,
                    f"reset_detail_chart_{selected_source_id}_{selected_item_id}",
                )
                st.plotly_chart(
                    item_fig,
                    use_container_width=True,
                    key=f"detail_chart_{selected_source_id}_{selected_item_id}_{detail_reset_count}",
                    config={
                        "displayModeBar": True,
                        "displaylogo": False,
                        "modeBarButtonsToRemove": ["zoom2d", "select2d", "lasso2d"],
                    "scrollZoom": True,
                    "doubleClick": "reset",
                    },
                )
                st.caption(
                    "Перемещение — зажмите левую кнопку мыши и перетаскивайте график. "
                    "Масштаб — колесо мыши или кнопки «+» и «−» на панели. "
                    "Сброс — кнопка выше; общий интервал меняется настройкой «Период графика»."
                )

            if selected_metric == "illustrative_interest_index":
                st.info(
                    "Эти графики созданы только для демонстрации того, "
                    "как TrendScope может показывать рост, спад, сезонность "
                    "и резкие всплески. Для выводов о реальной популярности "
                    "используйте подтверждённые наблюдения из внешнего источника."
                )
            else:
                st.info(
                    "Google Trends показывает относительный интерес к поисковому "
                    "запросу внутри выбранной выгрузки. Он не означает количество "
                    "запросов, продаж или покупок. Сравнивайте выгрузки только "
                    "при совпадающих параметрах региона, периода, категории "
                    "и набора поисковых запросов."
                )
        else:
            st.info("В выбранном наборе пока нет данных для построения графиков.")
