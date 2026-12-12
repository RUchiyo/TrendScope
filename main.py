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
            <h1>Понимайте интерес к товарам<br>и сравнивайте предложения</h1>
            <p>
                Находите модели в каталоге, изучайте цены продавцов
                и смотрите, как меняется поисковый интерес к товарным темам.
                Все показатели сопровождаются указанием источника и ограничений.
            </p>
            <div class="hero-tags">
                <span>Каталог товаров</span>
                <span>Поисковый интерес</span>
                <span>История цен</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("С чего начать?")

    action_col1, action_col2 = st.columns(2)

    with action_col1:
        with st.container(border=True):
            st.markdown("#### 1. Найти товар")
            st.write(
                "Откройте каталог, выберите модель или серию, "
                "посмотрите варианты и предложения продавцов."
            )
            st.button(
                "Перейти в каталог",
                key="home_go_catalog",
                on_click=navigate_to,
                args=("Каталог",),
                use_container_width=True,
            )

    with action_col2:
        with st.container(border=True):
            st.markdown("#### 2. Изучить показатели")
            st.write(
                "Посмотрите историю цен и сравните динамику поискового "
                "интереса Labubu, Pop It и Spinner."
            )
            st.button(
                "Открыть аналитику",
                key="home_go_analytics",
                on_click=navigate_to,
                args=("Аналитика",),
                use_container_width=True,
            )

    st.divider()
    st.subheader("Данные в системе")

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Моделей товаров", counts["products"])
    metric2.metric("Предложений · демо", counts["offers"])
    metric3.metric("Наблюдений цен · демо", counts["price_observations"])
    metric4.metric("Наблюдений Google Trends", counts["popularity_observations"])

    st.caption(
        "Поисковый интерес импортирован из выгрузки Google Trends. "
        "Предложения продавцов и история цен пока демонстрационные."
    )

    st.divider()
    st.subheader("Модели в каталоге")
    st.caption(
        "Предварительный список товаров. Цены в таблице демонстрационные; "
        "для просмотра вариантов используйте раздел «Каталог»."
    )

    if products:
        display_rows = []
        for product in products:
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
    st.caption("Сначала найдите интересующий товар, затем откройте его карточку для сравнения предложений.")

    series_options = sorted({
        p["series"]
        for p in products
        if p["series"]
    })

    with st.container(border=True):
        st.markdown('<div class="search-panel-title">Поиск по каталогу</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="search-panel-hint">Введите название товарной темы, модели или серии. Например: Labubu, Pop It или Have a Seat.</div>',
            unsafe_allow_html=True,
        )

        search_col, series_col = st.columns([2.3, 1])

        with search_col:
            search = st.text_input(
                "Название товара или серии",
                placeholder="Начните вводить название…",
                key="catalog_search",
                help="Поиск выполняется одновременно по товарной теме, названию модели и серии.",
                label_visibility="visible",
            )

        with series_col:
            selected_series = st.selectbox(
                "Фильтр по серии",
                ["Все серии"] + series_options,
                key="catalog_series",
                help="Оставляет в результатах только выбранную серию.",
            )

    search_query = search.strip().casefold()

    filtered = [
        p for p in products
        if (
            search_query in (
                (p["item_name"] or "") + " " +
                (p["product_name"] or "") + " " +
                (p["series"] or "")
            ).casefold()
        )
        and (
            selected_series == "Все серии"
            or p["series"] == selected_series
        )
    ]

    result_col, sort_col = st.columns([1.5, 1])
    with result_col:
        st.markdown(f"**Найдено моделей: {len(filtered)} из {len(products)}**")
    with sort_col:
        sort_option = st.selectbox(
            "Сортировка результатов",
            [
                "По названию",
                "Сначала больше предложений",
                "Сначала дешевле · демо-цены",
            ],
            key="catalog_sort",
        )

    if sort_option == "Сначала больше предложений":
        filtered.sort(key=lambda product: product["offers_count"], reverse=True)
    elif sort_option == "Сначала дешевле · демо-цены":
        filtered.sort(
            key=lambda product: (
                product["min_price"] is None,
                product["min_price"] or float("inf"),
            )
        )
    else:
        filtered.sort(key=lambda product: (
            product["item_name"].casefold(),
            product["product_name"].casefold(),
        ))

    if filtered:
        display_rows = []

        for product in filtered:
            display_rows.append({
                "Товарная тема": product["item_name"],
                "Модель": product["product_name"],
                "Серия": product["series"] or "Не указана",
                "Предложений · демо": product["offers_count"],
                "Минимальная цена · демо": format_price(product["min_price"]),
                "Максимальная цена · демо": format_price(product["max_price"]),
            })

        st.dataframe(
            pd.DataFrame(display_rows),
            use_container_width=True,
            hide_index=True,
        )

        st.divider()
        st.subheader("Карточка выбранной модели")
        st.caption("Выберите модель, чтобы посмотреть варианты и предложения продавцов.")

        selected_id = st.selectbox(
            "Модель",
            options=[p["product_id"] for p in filtered],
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
            "Ничего не найдено. Проверьте написание названия "
            "или выберите фильтр «Все серии»."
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
                show_range_slider=len(price_df) >= 20,
            )
            st.plotly_chart(price_fig, use_container_width=True)
            st.caption(
                "Линия показывает цену каждого предложения во времени. "
                "Наведите курсор на точку, чтобы увидеть дату, цену и продавца."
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
            st.markdown(
                '<div class="chart-guide"><b>Как читать график:</b> по горизонтали — дата, по вертикали — относительный индекс Google Trends от 0 до 100. Каждая линия соответствует отдельной товарной теме. Наведите курсор, чтобы сравнить значения на одной неделе; ползунок под графиком помогает приблизить нужный период.</div>',
                unsafe_allow_html=True,
            )

            comparison_fig = px.line(
                popularity_df,
                x="observed_at",
                y="value",
                color="item_name",
                color_discrete_map={
                    "Labubu": "#55C8B8",
                    "Pop It": "#8F8CE8",
                    "Spinner": "#E2B66D",
                },
                labels={
                    "observed_at": "Дата",
                    "value": "Относительный индекс",
                    "item_name": "Товарная тема",
                },
                title="Поисковый интерес: сравнение товарных тем",
            )
            comparison_fig.update_yaxes(
                range=[0, 100],
                tickmode="linear",
                dtick=25,
                title="Относительный индекс (0–100)",
            )
            style_time_series_chart(comparison_fig, show_range_slider=True)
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
                    tickmode="linear",
                    dtick=25,
                    title="Относительный индекс (0–100)",
                )

                peak_point = item_df[
                    item_df["observed_at"] == pd.to_datetime(summary["peak_date"])
                ]
                if not peak_point.empty:
                    item_fig.add_scatter(
                        x=peak_point["observed_at"],
                        y=peak_point["value"],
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

                style_time_series_chart(item_fig, show_range_slider=True)
                st.plotly_chart(item_fig, use_container_width=True)
                st.caption(
                    "Средние показатели и сравнение недель выше рассчитаны "
                    "по всей загруженной истории, а не только по видимой части графика."
                )

            st.info(
                "Индекс Google Trends показывает относительный интерес "
                "к поисковому запросу в пределах выбранной выгрузки. "
                "Он не является количеством запросов, продаж или покупок. "
                "Сравнение разных выгрузок допустимо только при совпадающих "
                "настройках региона, периода и набора запросов."
            )
        else:
            st.info("В выбранном наборе нет доступных наблюдений для анализа.")
