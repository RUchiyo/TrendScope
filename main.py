import sqlite3
from math import ceil
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from product_images import download_product_image

from database.db import DB_PATH, get_connection
from database.bootstrap import ensure_database_ready
from database.seed import CATALOG_PRODUCTS
from database.showcase import (
    SHOWCASE_ITEM_NAMES,
    SHOWCASE_PRODUCT_NAMES,
    get_demo_observations,
)
from catalog_search import filter_catalog_products
from catalog_analytics import POPULARITY_CONTEXT_ITEMS, sort_products_by_popularity

from analytics import (
    calculate_price_statistics,
    format_price as format_currency_price,
)
from popularity import (
    DEFAULT_RECENT_PERIODS,
    calculate_popularity_summary,
    get_popularity_history,
    get_popularity_items,
    get_popularity_sources,
    metric_display_name,
    has_multiple_observation_dates,
)


st.set_page_config(
    page_title="TrendScope",
    page_icon="📊",
    layout="wide",
)

# Подготовка базы выполняется один раз на процесс приложения, а не при каждом
# Streamlit rerun. Путь входит в ключ кэша, чтобы тестовые базы не смешивались.
@st.cache_resource(show_spinner=False)
def _prepare_database_for_path(database_path: str):
    if database_path != str(DB_PATH):
        raise RuntimeError("Путь базы данных изменился во время подготовки.")
    return ensure_database_ready()


# При первом запуске создаём SQLite, каталог и стартовые проверенные цены.
try:
    BOOTSTRAP_STATUS = _prepare_database_for_path(str(DB_PATH))
except Exception as error:
    st.error(f"Не удалось подготовить базу данных TrendScope: {error}")
    st.info(
        "Проверьте доступ на запись к папке data и корректность файлов "
        "каталога и стартового импорта цен."
    )
    st.stop()

# В интерфейсе оставлена компактная подборка из десяти моделей, для которых
# подготовлены фотографии, датированные снимки предложений и учебные ряды.
CATALOG_ITEM_NAMES = list(SHOWCASE_ITEM_NAMES)
CATALOG_PRODUCT_NAMES = list(SHOWCASE_PRODUCT_NAMES)

# Единая светлая тема графиков Plotly.
px.defaults.template = "plotly_white"

# Единая настройка панели инструментов для всех графиков.
PLOTLY_CONFIG = {
    "displayModeBar": True,
    "displaylogo": False,
    "modeBarButtonsToAdd": [
        "pan2d", "zoom2d", "zoomIn2d", "zoomOut2d",
        "autoScale2d", "resetScale2d",
    ],
    "modeBarButtonsToRemove": ["select2d", "lasso2d"],
    "scrollZoom": True,
    "doubleClick": "reset",
}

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
    .ts-product-photo {
        position: relative;
        display: grid;
        place-items: center;
        width: 100%;
        aspect-ratio: 1 / 1;
        overflow: hidden;
        border: 1px solid var(--ts-line);
        border-radius: 12px;
        background: #121D28;
    }
    .ts-product-photo img {
        position: relative;
        z-index: 1;
        width: 100%;
        height: 100%;
        object-fit: contain;
        padding: 0.55rem;
    }
    .ts-photo-fallback {
        position: absolute;
        inset: 0;
        display: grid;
        place-items: center;
        padding: 1rem;
        color: var(--ts-muted);
        font-size: 0.78rem;
        text-align: center;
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
    
    /* Финальная светлая палитра: контрастный белый интерфейс с бирюзовым акцентом. */
    :root {
        color-scheme: light;
        --ts-bg: #F4F7FB;
        --ts-panel: #FFFFFF;
        --ts-panel-raised: #F8FAFC;
        --ts-line: #E2E8F0;
        --ts-text: #172033;
        --ts-muted: #64748B;
        --ts-accent: #0F766E;
        --ts-accent-soft: #E6F4F1;
        --ts-violet: #635BDB;
    }
    .stApp, [data-testid="stAppViewContainer"] { background: #F4F7FB !important; color: #172033 !important; }
    [data-testid="stHeader"] { background: #F4F7FB !important; }
    [data-testid="stMainBlockContainer"] { color: #172033; }
    [data-testid="stSidebar"] { background: #FFFFFF !important; border-right: 1px solid #E2E8F0 !important; }
    [data-testid="stSidebar"] * { color: #334155; }
    h1, h2, h3, p, li, label, [data-testid="stMarkdownContainer"] { color: #263449; }
    [data-testid="stCaptionContainer"], .catalog-card-caption, .search-panel-hint { color: #64748B !important; }
    .brand-name, .search-panel-title { color: #172033 !important; }
    .hero-panel { background: linear-gradient(120deg, #E8F5F2, #EFF6FF) !important; border-color: #CDE7E1 !important; box-shadow: 0 10px 28px rgba(15, 45, 65, .06) !important; }
    .hero-panel h1 { color: #142D35 !important; }
    .hero-panel p { color: #475569 !important; }
    .hero-label, .page-eyebrow { color: #0F766E !important; }
    .hero-tags span { color: #155E57 !important; background: #DDF2EC !important; border-color: #B8E3D8 !important; }
    [data-testid="stMetric"] { background: #FFFFFF !important; border: 1px solid #E2E8F0 !important; box-shadow: 0 5px 16px rgba(15, 23, 42, .04) !important; }
    [data-testid="stMetricLabel"] { color: #64748B !important; }
    [data-testid="stMetricValue"] { color: #172033 !important; }
    [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stAlert"], .search-panel { background: #FFFFFF !important; border-color: #E2E8F0 !important; }
    [data-testid="stDataFrame"], [data-testid="stPlotlyChart"] { background: #FFFFFF !important; border-color: #E2E8F0 !important; }
    [data-testid="stTextInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"] > div, [data-testid="stNumberInput"] input, [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        background: #FFFFFF !important; color: #172033 !important; border-color: #CBD5E1 !important;
    }
    [data-testid="stTextInput"] input::placeholder { color: #94A3B8 !important; }
    [data-testid="stTextInput"] input:focus { border-color: #0F766E !important; box-shadow: 0 0 0 1px #0F766E !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"] { background: #E6F4F1 !important; border-color: #B7DDD5 !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #F1F8F6 !important; }
    .chart-guide { color: #475569 !important; background: #EAF5F2 !important; border-left-color: #0F766E !important; }
    .stButton button, [data-testid="stDownloadButton"] button { background: #0F766E !important; color: #FFFFFF !important; border-color: #0F766E !important; }
    .stButton button:hover, [data-testid="stDownloadButton"] button:hover { background: #115E59 !important; color: #FFFFFF !important; }
    [data-testid="stImage"] img { background: #FFFFFF !important; border-color: #E2E8F0 !important; }
    .ts-product-photo { background: #FFFFFF !important; border-color: #E2E8F0 !important; }
    hr { border-color: #E2E8F0 !important; }
    
    /* Итоговая спокойная светлая палитра: прохладный фон, белые карточки,
       мягкий мятный акцент и единая контрастность основных элементов. */
    :root {
        --ts-bg: #F5F8FB;
        --ts-panel: #FFFFFF;
        --ts-panel-raised: #F9FBFD;
        --ts-line: #DCE6ED;
        --ts-text: #233447;
        --ts-muted: #64788A;
        --ts-accent: #147D72;
        --ts-accent-soft: #E5F3F0;
        --ts-violet: #7774C8;
    }
    .stApp {
        background: linear-gradient(145deg, #F8FAFC 0%, #F0F6F5 52%, #F3F6FB 100%) !important;
        color: #233447 !important;
    }
    [data-testid="stAppViewContainer"] { background: transparent !important; }
    [data-testid="stHeader"] {
        background: rgba(248, 250, 252, 0.97) !important;
        border-bottom: 1px solid #E1E9EF !important;
    }
    [data-testid="stSidebar"] {
        background: #F7FAFC !important;
        border-right: 1px solid #DFE8EE !important;
    }
    [data-testid="stSidebar"] * { color: #34495D !important; }
    [data-testid="stMainBlockContainer"] { color: #233447 !important; }
    h1, h2, h3, h4, p, li, label,
    [data-testid="stMarkdownContainer"] {
        color: #26394D;
    }
    [data-testid="stCaptionContainer"] {
        color: #667B8E !important;
    }
    .sidebar-brand, .brand-name { color: #20384B !important; }
    .hero-panel {
        background: linear-gradient(120deg, #E8F4F1 0%, #EEF4FC 100%) !important;
        border: 1px solid #D4E5E3 !important;
        box-shadow: 0 10px 28px rgba(32, 57, 78, .055) !important;
    }
    .hero-panel h1 { color: #1D3548 !important; }
    .hero-panel p { color: #52677A !important; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255,255,255,.94) !important;
        border-color: #DDE7EE !important;
        box-shadow: 0 5px 16px rgba(31, 55, 75, .035);
    }
    [data-testid="stMetric"] {
        background: #FFFFFF !important;
        border: 1px solid #DDE7EE !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(31,55,75,.035) !important;
    }
    [data-testid="stMetricLabel"] { color: #63788B !important; }
    [data-testid="stMetricValue"] { color: #20384B !important; }
    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input,
    [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        background: #FFFFFF !important;
        color: #253A4D !important;
        border-color: #CFDCE5 !important;
    }
    [data-testid="stTextInput"] input::placeholder { color: #91A1AF !important; }
    [data-testid="stRadio"] [role="radiogroup"] {
        gap: .45rem;
        flex-wrap: wrap;
    }
    [data-testid="stRadio"] [role="radiogroup"] label {
        border: 1px solid #D7E3EA !important;
        border-radius: 999px !important;
        padding: .38rem .9rem !important;
        background: #FFFFFF !important;
        color: #40586B !important;
    }
    [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
        background: #E5F3F0 !important;
        border-color: #8FC8BC !important;
        color: #155F58 !important;
    }
    .stButton button, [data-testid="stDownloadButton"] button {
        background: #147D72 !important;
        color: #FFFFFF !important;
        border-color: #147D72 !important;
        border-radius: 10px !important;
    }
    .stButton button:hover, [data-testid="stDownloadButton"] button:hover {
        background: #10665E !important;
        border-color: #10665E !important;
    }
    [data-testid="stAlert"] {
        border-radius: 12px !important;
        border-color: #DCE7ED !important;
        background: #F9FCFD !important;
    }
    [data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {
        background: #FFFFFF !important;
        border: 1px solid #DDE7EE !important;
        border-radius: 14px !important;
    }
    [data-testid="stImage"] img {
        border-radius: 12px !important;
        border: 1px solid #E2EAF0 !important;
        background: #FFFFFF !important;
    }
    .chart-guide {
        color: #52677A !important;
        background: #E9F4F1 !important;
        border-left-color: #147D72 !important;
    }
    hr { border-color: #E1E9EF !important; }

    </style>
    """,
    unsafe_allow_html=True,
)



def style_time_series_chart(fig, show_range_slider=False):
    """Единообразно оформляет временной график и его подсказки."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0, 0, 0, 0)",
        plot_bgcolor="rgba(0, 0, 0, 0)",
        font=dict(color="#334155", size=12),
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
        gridcolor="#E2E8F0",
        zerolinecolor="#CBD5E1",
        title_standoff=10,
    )

    if show_range_slider:
        fig.update_xaxes(
            rangeslider=dict(
                visible=True,
                thickness=0.075,
                bgcolor="#F1F5F9",
                bordercolor="rgba(170, 190, 205, 0.16)",
                borderwidth=1,
            )
        )

    return fig


def clean_time_series(frame, x_column="observed_at", y_column="value"):
    """Нормализует даты и числа перед построением Plotly-графиков."""
    if frame is None or frame.empty:
        return pd.DataFrame(columns=list(frame.columns) if frame is not None else [])
    cleaned = frame.copy()
    if x_column not in cleaned.columns or y_column not in cleaned.columns:
        return pd.DataFrame(columns=cleaned.columns)
    cleaned[x_column] = pd.to_datetime(cleaned[x_column], errors="coerce")
    cleaned[y_column] = pd.to_numeric(cleaned[y_column], errors="coerce")
    cleaned = cleaned.dropna(subset=[x_column, y_column])
    return cleaned.sort_values(x_column, kind="stable").reset_index(drop=True)


PRODUCT_IMAGE_SLUGS = {
    "Labubu": "labubu",
    "Pop It": "pop-it",
    "Spinner": "spinner",
    "Sonny Angel": "sonny-angel",
    "Smiski": "smiski",
    "Hot Wheels": "hot-wheels",
    "Matchbox": "matchbox",
    "Beyblade X": "beyblade-x",
    "Mini Brands Really Works Vinyl": "mini-brands",
    "Фэнтезийные драконы": "dragons",
    "Коллекционные кошки": "cats",
    "Коллекционные собаки": "dogs",
    "Фигурки blind box": "blind-box",
    "Фигурки супергероев": "superheroes",
    "Gundam": "gundam",
    "Динозавры": "dinosaurs",
    "Инопланетные фигурки": "aliens",
    "Гоночные машинки": "racing-cars",
    "Коллекционные миниатюры": "mini-brands",
    "REDMI Buds 6 Play": "earbuds",
    "Soundcore Select 4 Go": "speaker",
    "Logitech Pebble Mouse 2": "mouse",
    "Phomemo D30": "label-maker",
    "Xiaomi Smart Band 10": "smart-band",
    "Anker Nano Charger": "charger",
    "Xiaomi 22.5W Power Bank": "power-bank",
    "UGREEN Nexode 30W": "charger",
    "Антистресс-пельмень": "squishy-dumplings",
    "NeeDoh Nice Cube": "squishy-dumplings",
    "NeeDoh Nice Cube Swirl": "squishy-dumplings",
    "NeeDoh Nice Ice Baby": "squishy-dumplings",
    "Teenie NeeDoh": "squishy-dumplings",
    "KPop Demon Hunters Cards": "trading-cards",
    "KPop Demon Hunters Keychains": "blind-box",
    "5 Surprise A-Lot-A Axolotls": "blind-box",
    "Fuggler Mini Fuggmutts": "blind-box",
    "Furby Furblets Derpy Tiger": "blind-box",
    "Pokémon Sitting Cuties": "mini-brands",
    "Monopoly Deal": "trading-cards",
    "Hello Kitty Keychain": "blind-box",
    "Furby Furblets Saja Boy Demon": "blind-box",
    "Furby Minis": "blind-box",
    "Squish-a-longs": "mini-brands",
    "Squishmallows Clips": "squish-clip",
    "Pokémon TCG Booster Pack": "trading-cards",
    "Magic: The Gathering": "trading-cards",
    "Nanoblock": "building-blocks",
    "Funko Bitty Pop!": "mini-brands",
    "Clickeez": "clickeez",
    "Rubik's Cube": "building-blocks",
    "Fisher-Price Little People": "mini-brands",
    "My Little Pony": "mini-brands",
    "Play-Doh": "squishy-dumplings",
    "UNO": "trading-cards",
    "Tamagotchi": "tamagotchi",
    "Disney Blind Box": "blind-box",
    "Pucky": "blind-box",
    "Hirono": "blind-box",
    "Crybaby": "blind-box",
    "Dimoo": "blind-box",
}


# Фотографии из публичных карточек магазинов и производителей.
# Если для темы нет фото, ниже используется локальная SVG-иллюстрация.
PRODUCT_PHOTOS = {
    "SKULLPANDA": {
        "url": "https://n.cdn.cdek.shopping/images/shopping/bc8d10513b354bc69cbfee034d1a8b70.jpg?v=1",
        "source": "CDEK.Shopping",
        "source_url": "https://cdek.shopping/p/24745896/figurka-pop-mart-skullpanda-image-of-reality-series-the-onlooker",
        "fallback_photos": [
            {
                "url": "https://item-shopping.c.yimg.jp/i/n/speedwagon_10014168",
                "source": "Yahoo! Shopping / SPW",
                "source_url": "https://store.shopping.yahoo.co.jp/speedwagon/10014168.html",
            }
        ],
    },
    "Labubu": {"url":"https://soleplier.com/cdn/shop/files/71eCKeIHKbL.jpg?crop=center&height=1600&v=1750527254&width=1600","source":"Soleplier","source_url":"https://soleplier.com/products/pop-mart-labubu-the-monsters-tasty-macarons-vinyl-plush-pendant-single-blind-box"},
    "Sonny Angel": {"url":"https://shoppu.co.il/cdn/shop/products/ani3_image03.png?v=1577201399&width=1000","source":"Shoppu","source_url":"https://shoppu.co.il/products/sonny-angel-animal-3"},
    "Smiski": {"url":"https://mynekoshop.com/cdn/shop/files/products_thumbnail_smiski_living_01.jpg?v=1735339709&width=1445","source":"My Neko Shop","source_url":"https://mynekoshop.com/products/smiski-living-series-blind-box"},
    "REDMI Buds 6 Play": {"url":"https://www.firstshop.co.za/cdn/shop/files/bhr8773gl-headphones-earbuds-1224205949.jpg?v=1772117906&width=640","source":"FirstShop","source_url":"https://www.firstshop.co.za/products/xiaomi-redmi-buds-6-play-white-bhr8773gl-380274"},
    "Soundcore Select 4 Go": {"url":"https://img.pchome.com.tw/cs/items/DCAIALA900I6VVK/000001_1734674235.jpg","source":"PChome","source_url":"https://24h.pchome.com.tw/prod/DCAIAL-A900I6VVK"},
    "Mini Brands Really Works Vinyl": {"url":"https://www.thetoyshop.com/medias/1200Wx1200H-583203-Primary?context=bWFzdGVyfGltYWdlc3wzNDk1MDN8aW1hZ2UvanBlZ3xhRGRrTDJneFl5OHhNamMwT1RJek5USTFOek0zTkM4eE1qQXdWM2d4TWpBd1NGODFPRE15TUROZlVISnBiV0Z5ZVF8MGE4MDZlMTMzMmNhNDA2YzE5MDU4YmI1NmVhZDRhYmNiMWVhMTIyNDhkNGI3Njk3OGU1OTU0NWJlZWUwMTA5Mw","source":"The Toy Shop","source_url":"https://www.thetoyshop.com/pocket-money/blind-bags/Mini-Brands-Really-Works-Vinyl-Playset-Series-1-By-ZURU/p/583203"},
    "Xiaomi Smart Band 10": {"url":"https://percdn.com/f/370936/cG96YWFtNG0vcUp3ZUdGckg4OG5icmdQYmNFPQ/p/xiaomi-smart-band-10-midnight-black-87070395-sw800sh800.png","source":"DigiKey Computer","source_url":"https://www.digikeycomputer.com/en/xiaomi-smart-band-10-midnight-black"},
    "Beyblade X": {"url":"https://store.401games.ca/cdn/shop/files/81JR0WDUMOL_2000x.jpg?v=1721855804","source":"401 Games","source_url":"https://store.401games.ca/products/beyblade-x-starter-pack-various-starter-packs"},
    "Phomemo D30": {"url":"https://i.ebayimg.com/images/g/HP0AAOSwisdnTaEs/s-l400.jpg","source":"eBay","source_url":"https://www.ebay.co.uk/itm/316019877124"},
    "Logitech Pebble Mouse 2": {"url":"https://bizweb.dktcdn.net/100/329/122/products/chuot-khong-day-logitech-pebble-m350s-8-88548901-b21f-465f-9dba-a96b75d90070.jpg?v=1694057573480","source":"MemoryZone","source_url":"https://memoryzone.com.vn/chuot-khong-day-logitech-pebble-mouse-2-m350s"},
    "Xiaomi 22.5W Power Bank": {"url":"https://laptopmarket.az/image/cache/catalog/Xiaomi-Power-Bank-3-10000mAh-22-5W-PB100DZM-QC3-0-PD-Type-C-Two-way-Fast01-1000x1000.jpg","source":"LaptopMarket","source_url":"https://laptopmarket.az/xiaomi-22-5w-power-bank-10000-mah"},
    "Hello Kitty Keychain": {"url":"https://meccha-japan.com/258660-large_default/plush-keychain-hello-kitty.jpg","source":"Meccha Japan","source_url":"https://meccha-japan.com/en/mascots-plush-keychains/65499-plush-keychain-hello-kitty.html"},
    "Anker Nano Charger": {"url":"https://cdn.shopify.com/s/files/1/0493/9834/9974/products/A2147121_TD02.jpg?v=1740137317","source":"Anker","source_url":"https://www.anker.com/products/a2147"},
    "UGREEN Nexode 30W": {"url":"https://uk.ugreen.com/cdn/shop/files/ugreen-nexode-30w-gan-wall-charger-4.jpg?v=1704876450","source":"UGREEN","source_url":"https://uk.ugreen.com/products/ugreen-nexode-30w-gan-wall-charger?variant=46965226832178"},
    "Hot Wheels": {"url":"https://99diecast.com/cdn/shop/files/HW-HKC77_front_700x700.jpg?v=1732386567","source":"99Diecast","source_url":"https://99diecast.com/products/hot-wheels-mclaren-f1-car-culture-2024"},
    "NeeDoh Nice Cube": {"url":"https://hypeselection.com/cdn/shop/files/hypeselection-blue-squishy-fidget-toy-a1b2c3d4_efa85291-1715-4ee0-8c4f-18e640e21e9e.webp?v=1776987009&width=720","source":"HypeSelection","source_url":"https://hypeselection.com/products/needoh-nice-cube-blue-squishy-fidget-toy"},
    "My Little Pony": {"url":"https://catalog-cdn.detmir.st/media/SJAOS3pgGEteA1NRmu0kABvsLO9V_Z26gRjxKmqgm4w%3D.jpeg","source":"Детский мир","source_url":"https://www.detmir.ru/product/index/id/3491206/"},
    "UNO": {"url":"https://shop.mattel.com.au/cdn/shop/files/w2087.png?v=1688900884&width=1445","source":"Mattel","source_url":"https://shop.mattel.com/products/uno-gdj85"},
    "Fuggler Mini Fuggmutts": {
        "url": "https://static.wixstatic.com/media/2347e8_49065038a5a94bb9a2d4120880cda0e4~mv2.webp/v1/fill/w_1000%2Ch_1000%2Cal_c%2Cq_85%2Cenc_avif%2Cquality_auto/2347e8_49065038a5a94bb9a2d4120880cda0e4~mv2.webp",
        "source": "Collector Barbie",
        "source_url": "https://www.collectorbarbie.com/product-page/fuggler-toys",
    },
    "KPop Demon Hunters Cards": {
        "url": "https://down-tw.img.susercontent.com/file/tw-11134207-81ztj-mid9c78bj18g90",
        "source": "Shopee",
        "source_url": "https://shopee.tw/",
    },
    "Pokémon TCG Booster Pack": {
        "url": "https://animalkingdoms.co.nz/cdn/shop/files/184-85324-Koraidon_1200x1200.jpg?v=1684554212",
        "source": "Animal Kingdoms",
        "source_url": "https://animalkingdoms.co.nz/products/pokemon-tcg-scarlet-violet-booster-pack-koraidon-art",
    },
    "Tamagotchi": {
        "url": "https://www.getuscart.com/images/thumbs/1156795_tamagotchi-original-90s-updated-logo.jpeg",
        "source": "GetUSCart",
        "source_url": "https://www.getuscart.com/tamagotchi-original-90s-updated-logo",
    },
}


def get_product_image(item_name):
    """Возвращает тематическую SVG-иллюстрацию или общий безопасный fallback."""
    products_dir = Path(__file__).resolve().parent / "assets" / "products"
    slug = PRODUCT_IMAGE_SLUGS.get(item_name)
    if slug:
        image_path = products_dir / f"{slug}.svg"
        if image_path.is_file():
            return image_path

    # Ни одна карточка каталога не должна оставаться без визуального заполнения.
    placeholder = products_dir / "product-placeholder.svg"
    return placeholder if placeholder.is_file() else None


@st.cache_data(ttl=6 * 60 * 60, show_spinner=False)
def get_cached_product_photo(url, source_url=None):
    """Загружает фото на сервере приложения, чтобы браузер не зависел от региона пользователя."""
    return download_product_image(url, referer=source_url)


def render_product_image(item_name, product_name=None):
    """Загружает фото на сервере и показывает его через Streamlit.

    Браузер пользователя больше не обращается к внешним CDN напрямую.
    При недоступности всех фото всегда используется локальный SVG.
    """
    photo = PRODUCT_PHOTOS.get(product_name) if product_name else None
    if photo is None:
        photo = PRODUCT_PHOTOS.get(item_name)

    if photo:
        for candidate in [photo, *photo.get("fallback_photos", [])]:
            photo_bytes = get_cached_product_photo(
                candidate["url"], candidate.get("source_url")
            )
            if photo_bytes:
                st.image(photo_bytes, width="stretch")
                st.caption(
                    f'Фото товара · [источник: {candidate["source"]}]'
                    f'({candidate["source_url"]}).'
                )
                return True

    image_path = get_product_image(item_name)
    if image_path is not None:
        svg_content = image_path.read_text(encoding="utf-8")
        svg_start = svg_content.find("<svg")
        if svg_start >= 0:
            st.image(
                svg_content[svg_start:],
                width="stretch",
                caption="Локальная иллюстрация · не фотография товара",
            )
        if photo:
            st.caption(
                "Внешнее фото сейчас недоступно; показана локальная иллюстрация."
            )
        return False

    st.info("Фотография и локальная иллюстрация пока не добавлены.")
    return False


def select_catalog_product(product_id):
    """Открывает подробную карточку выбранной модели."""
    st.session_state["catalog_selected_product_id"] = product_id


def open_product_from_overview(product_id):
    """Открывает выбранную модель из блока популярных товаров."""
    st.session_state["catalog_selected_product_id"] = product_id
    st.session_state["page_navigation_catalog_first"] = "Каталог"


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


def render_price_history(history, chart_key_prefix):
    """Показывает отдельный график для каждой валюты без пересчёта курсов."""
    price_df = pd.DataFrame(history)
    if price_df.empty:
        st.info("История цен пока отсутствует.")
        return

    price_df = clean_time_series(price_df, "observed_at", "price")
    if price_df.empty:
        st.info("В истории цен нет корректных дат и числовых значений.")
        return

    if "currency" not in price_df.columns:
        price_df["currency"] = "RUB"
    price_df["currency"] = price_df["currency"].fillna("RUB").astype(str).str.upper()

    currencies = sorted(price_df["currency"].unique())
    if len(currencies) > 1:
        st.info(
            "В истории есть несколько валют. Они показаны на отдельных "
            "графиках и не складываются в общий ценовой ряд."
        )

    for currency in currencies:
        currency_df = price_df[price_df["currency"] == currency].copy()
        price_fig = px.line(
            currency_df,
            x="observed_at",
            y="price",
            color="seller",
            line_group="offer_id",
            markers=True,
            hover_data=["variant", "seller"],
            labels={
                "observed_at": "Дата наблюдения",
                "price": f"Цена ({currency})",
                "seller": "Продавец",
                "variant": "Вариант",
            },
            title=f"Изменение наблюдаемых цен — {currency}",
        )
        style_time_series_chart(price_fig)
        price_fig.update_layout(
            legend_title_text="Продавец",
            dragmode="pan",
            height=390,
        )

        safe_currency = "".join(ch for ch in currency if ch.isalnum())
        reset_count = chart_reset_button(
            f"{chart_key_prefix}_{safe_currency}_reset",
            f"{chart_key_prefix}_{safe_currency}_reset_button",
        )
        st.plotly_chart(
            price_fig,
            width="stretch",
            key=f"{chart_key_prefix}_{safe_currency}_{reset_count}",
            config=PLOTLY_CONFIG,
        )

    st.caption(
        "Линия показывает цену каждого предложения во времени. "
        "Перемещение — перетаскивание левой кнопкой мыши; масштаб — "
        "колесо или кнопки «+» и «−» на панели. Сброс — кнопка выше."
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
    """Получает показатели для десяти моделей демонстрационной подборки."""
    item_marks = ", ".join("?" for _ in CATALOG_ITEM_NAMES)
    product_marks = ", ".join("?" for _ in CATALOG_PRODUCT_NAMES)
    item_params = tuple(CATALOG_ITEM_NAMES)
    product_params = tuple(CATALOG_PRODUCT_NAMES)
    combined_params = (*item_params, *product_params)

    queries = {
        "tracked_items": (
            "SELECT COUNT(*) AS total FROM tracked_items "
            f"WHERE name IN ({item_marks})"
        ),
        "products": (
            "SELECT COUNT(*) AS total FROM products p "
            "JOIN tracked_items ti ON ti.id = p.tracked_item_id "
            f"WHERE ti.name IN ({item_marks}) AND p.name IN ({product_marks})"
        ),
        "offers": (
            "SELECT COUNT(*) AS total FROM offers o "
            "JOIN products p ON p.id = o.product_id "
            "JOIN tracked_items ti ON ti.id = p.tracked_item_id "
            f"WHERE ti.name IN ({item_marks}) AND p.name IN ({product_marks}) "
            "AND o.is_active = 1"
        ),
        "price_observations": (
            "SELECT COUNT(*) AS total FROM price_observations po "
            "JOIN offers o ON o.id = po.offer_id "
            "JOIN products p ON p.id = o.product_id "
            "JOIN tracked_items ti ON ti.id = p.tracked_item_id "
            f"WHERE ti.name IN ({item_marks}) AND p.name IN ({product_marks})"
        ),
        "popularity_observations": (
            "SELECT COUNT(*) AS total FROM popularity_observations po "
            "JOIN tracked_items ti ON ti.id = po.tracked_item_id "
            f"WHERE ti.name IN ({item_marks})"
        ),
    }

    return {
        "tracked_items": fetch_all(queries["tracked_items"], item_params)[0]["total"],
        "products": fetch_all(queries["products"], combined_params)[0]["total"],
        "offers": fetch_all(queries["offers"], combined_params)[0]["total"],
        "price_observations": fetch_all(queries["price_observations"], combined_params)[0]["total"],
        "popularity_observations": fetch_all(queries["popularity_observations"], item_params)[0]["total"],
    }


def get_price_currencies():
    """Возвращает валюты последних наблюдений выбранных десяти моделей."""
    placeholders = ", ".join("?" for _ in CATALOG_ITEM_NAMES)
    product_placeholders = ", ".join("?" for _ in CATALOG_PRODUCT_NAMES)
    query = f"""
        SELECT DISTINCT UPPER(po.currency) AS currency
        FROM offers o
        JOIN products p ON p.id = o.product_id
        JOIN tracked_items ti ON ti.id = p.tracked_item_id
        JOIN price_observations po
            ON po.id = (
                SELECT latest.id
                FROM price_observations latest
                WHERE latest.offer_id = o.id
                ORDER BY latest.observed_at DESC, latest.id DESC
                LIMIT 1
            )
        WHERE ti.name IN ({placeholders})
            AND p.name IN ({product_placeholders})
            AND o.is_active = 1
            AND po.currency IS NOT NULL
        ORDER BY currency
    """
    return [
        row["currency"]
        for row in fetch_all(
            query, (*CATALOG_ITEM_NAMES, *CATALOG_PRODUCT_NAMES)
        )
    ]


def get_products(currency=None):
    """Получает только десять выбранных моделей; валюта не пересчитывается."""
    placeholders = ", ".join("?" for _ in CATALOG_ITEM_NAMES)
    product_placeholders = ", ".join("?" for _ in CATALOG_PRODUCT_NAMES)
    query = f"""
        SELECT
            ti.name AS item_name,
            ti.id AS tracked_item_id,
            ti.category,
            p.id AS product_id,
            p.name AS product_name,
            p.brand,
            p.series,
            p.description,
            p.official_url,

            COUNT(DISTINCT o.id) AS offers_count,
            COUNT(DISTINCT lp.currency) AS price_currency_count,
            CASE
                WHEN COUNT(DISTINCT lp.currency) = 1 THEN MIN(lp.price)
                ELSE NULL
            END AS min_price,
            CASE
                WHEN COUNT(DISTINCT lp.currency) = 1 THEN MAX(lp.price)
                ELSE NULL
            END AS max_price,
            CASE
                WHEN COUNT(DISTINCT lp.currency) = 1 THEN MAX(lp.currency)
                ELSE NULL
            END AS price_currency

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
            AND (? IS NULL OR UPPER(lp.currency) = ?)

        WHERE ti.name IN ({placeholders})
            AND p.name IN ({product_placeholders})

        GROUP BY p.id
        HAVING (? IS NULL OR COUNT(DISTINCT lp.currency) > 0)
        ORDER BY ti.name, p.name
    """

    return fetch_all(
        query,
        (currency, currency, *CATALOG_ITEM_NAMES, *CATALOG_PRODUCT_NAMES, currency),
    )


def get_offers(product_id):
    """Получает предложения продавцов для выбранной модели."""

    query = """
        SELECT
            o.id AS offer_id,
            o.seller,
            o.variant,
            s.name AS source_name,
            o.url AS offer_url,
            lp.price AS current_price,
            lp.currency AS currency,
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
            po.currency,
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


def format_price(value, currency="RUB"):
    return format_currency_price(value, currency)


def get_product_popularity_history(product):
    """Получает реальные сигналы для модели и её товарной темы."""
    context_names = POPULARITY_CONTEXT_ITEMS.get(product["item_name"], ())
    context_clause = ""
    params = [product["product_id"], product.get("tracked_item_id")]

    if context_names:
        placeholders = ", ".join("?" for _ in context_names)
        context_clause = f" OR ti.name IN ({placeholders})"
        params.extend(context_names)

    query = f"""
        SELECT
            po.id,
            po.product_id,
            po.tracked_item_id,
            ti.name AS tracked_item_name,
            po.metric,
            po.value,
            po.unit,
            po.observed_at,
            s.name AS source_name,
            s.url AS source_url
        FROM popularity_observations po
        JOIN sources s ON s.id = po.source_id
        LEFT JOIN tracked_items ti ON ti.id = po.tracked_item_id
        WHERE po.product_id = ?
            OR po.tracked_item_id = ?
            {context_clause}
        ORDER BY po.metric, po.unit, po.observed_at, po.id
    """
    return fetch_all(query, tuple(params))


def render_product_analytics(product, chart_key_prefix, include_price_history=True):
    """Рисует все доступные графики цены и популярности без смешения метрик."""
    st.markdown("**Цены и рыночные показатели**")
    charts_rendered = 0

    price_history = get_price_history(product["product_id"])
    if price_history:
        price_df = clean_time_series(
            pd.DataFrame(price_history), "observed_at", "price"
        )
        if not price_df.empty:
            price_df["currency"] = price_df["currency"].fillna("RUB").astype(str).str.upper()

        for currency in sorted(price_df["currency"].unique()):
            currency_df = price_df[price_df["currency"] == currency].copy()
            dates_count = currency_df["observed_at"].nunique()

            if include_price_history and dates_count >= 2:
                price_fig = px.line(
                    currency_df,
                    x="observed_at",
                    y="price",
                    color="seller",
                    line_group="offer_id",
                    markers=True,
                    hover_data=["variant", "seller"],
                    labels={
                        "observed_at": "Дата",
                        "price": f"Цена ({currency})",
                        "seller": "Продавец",
                        "variant": "Вариант",
                    },
                    title=f"История цен — {currency}",
                )
                style_time_series_chart(price_fig)
                price_fig.update_layout(height=300, dragmode="pan")
                st.plotly_chart(
                    price_fig,
                    width="stretch",
                    key=f"{chart_key_prefix}_price_history_{currency}",
                    config=PLOTLY_CONFIG,
                )
                charts_rendered += 1

            latest_by_offer = (
                currency_df.sort_values(["observed_at", "id"])
                .groupby("offer_id", as_index=False)
                .tail(1)
            )
            if len(latest_by_offer) >= 2:
                price_compare_fig = px.bar(
                    latest_by_offer,
                    x="seller",
                    y="price",
                    color="seller",
                    hover_data=["variant", "observed_at"],
                    labels={
                        "seller": "Продавец",
                        "price": f"Последняя цена ({currency})",
                        "variant": "Вариант",
                        "observed_at": "Дата наблюдения",
                    },
                    title=f"Сравнение предложений — {currency}",
                )
                style_time_series_chart(price_compare_fig)
                price_compare_fig.update_layout(
                    height=290,
                    showlegend=False,
                    dragmode="pan",
                )
                st.plotly_chart(
                    price_compare_fig,
                    width="stretch",
                    key=f"{chart_key_prefix}_price_compare_{currency}",
                    config=PLOTLY_CONFIG,
                )
                charts_rendered += 1
            elif include_price_history and dates_count < 2:
                latest_price = latest_by_offer.iloc[0]
                st.caption(
                    f'Цена зафиксирована {latest_price["observed_at"].date()}: '
                    f'{format_price(latest_price["price"], currency)}. '
                    "Для временного графика нужны новые наблюдения в другие даты."
                )
    else:
        st.caption("История цен для этой модели пока не внесена.")

    popularity_rows = get_product_popularity_history(product)
    popularity_df = pd.DataFrame(popularity_rows) if popularity_rows else pd.DataFrame()
    real_popularity = (
        popularity_df[
            popularity_df["metric"] != "illustrative_interest_index"
        ].copy()
        if not popularity_df.empty
        else pd.DataFrame()
    )

    if not real_popularity.empty:
        real_popularity = clean_time_series(
            real_popularity, "observed_at", "value"
        )
    if not real_popularity.empty:
        st.markdown("**Поисковый интерес и опубликованные рыночные сигналы**")
        grouped = real_popularity.groupby(
            ["source_name", "metric", "unit"],
            dropna=False,
            sort=True,
        )
        for index, ((source_name, metric, unit), group_df) in enumerate(grouped):
            chart_df = group_df.copy()
            chart_df["observed_at"] = pd.to_datetime(chart_df["observed_at"])
            label = metric_display_name(metric)
            is_index = metric == "interest_index"

            if is_index or chart_df["observed_at"].nunique() > 1:
                figure = px.line(
                    chart_df,
                    x="observed_at",
                    y="value",
                    markers=True,
                    labels={
                        "observed_at": "Дата наблюдения",
                        "value": unit or "Значение",
                    },
                    title=label,
                )
                if is_index:
                    figure.update_yaxes(
                        range=[0, 100],
                        tickmode="linear",
                        dtick=25,
                        title="Индекс (0–100)",
                    )
            else:
                chart_df["Показатель"] = chart_df["observed_at"].dt.strftime("%d.%m.%Y")
                figure = px.bar(
                    chart_df,
                    x="Показатель",
                    y="value",
                    hover_data=["source_name", "tracked_item_name"],
                    labels={
                        "Показатель": "Дата опубликованного значения",
                        "value": unit or "Значение",
                    },
                    title=f"{label} · опубликованный снимок",
                )
                figure.update_yaxes(rangemode="tozero")

            style_time_series_chart(figure)
            figure.update_layout(
                height=290,
                dragmode="pan",
                showlegend=False,
            )
            st.plotly_chart(
                figure,
                width="stretch",
                key=f"{chart_key_prefix}_popularity_{index}",
                config=PLOTLY_CONFIG,
            )
            charts_rendered += 1

            if source_name and chart_df["source_url"].notna().any():
                source_url = chart_df["source_url"].dropna().iloc[0]
                st.caption(f"Источник: [{source_name}]({source_url})")

    else:
        st.caption("Отдельные опубликованные показатели для этой модели пока не найдены.")

    demo_df = (
        popularity_df[
            popularity_df["metric"] == "illustrative_interest_index"
        ].copy()
        if not popularity_df.empty
        else pd.DataFrame()
    )
    if not demo_df.empty:
        with st.expander("Демонстрационный график (не реальные данные)", expanded=False):
            st.warning(
                "Условные значения созданы программно для демонстрации интерфейса. "
                "Их нельзя интерпретировать как реальные поисковые запросы или продажи."
            )
            demo_df["observed_at"] = pd.to_datetime(demo_df["observed_at"])
            demo_fig = px.line(
                demo_df,
                x="observed_at",
                y="value",
                markers=True,
                labels={
                    "observed_at": "Дата",
                    "value": "Условный индекс",
                },
                title="Иллюстративная динамика интереса",
            )
            demo_fig.update_yaxes(range=[0, 100], title="Условный индекс (0–100)")
            style_time_series_chart(demo_fig)
            demo_fig.update_layout(height=280, dragmode="pan")
            st.plotly_chart(
                demo_fig,
                width="stretch",
                key=f"{chart_key_prefix}_demo_popularity",
                config=PLOTLY_CONFIG,
            )
            charts_rendered += 1

    if charts_rendered == 0:
        st.info("Для этой модели пока нет рядов, из которых можно построить графики.")


def render_showcase_analytics(product, chart_key_prefix):
    """Один переключаемый график с понятной статистикой под ним."""
    st.markdown("#### Динамика показателей")
    st.warning(
        "Демонстрационная часть: условные цены, индекс интереса и количество "
        "предложений сгенерированы программно. Это НЕ реальные предложения "
        "магазинов, НЕ фактические цены и НЕ измерение продаж или спроса."
    )

    popularity_rows = get_product_popularity_history(product)
    wikipedia_rows = [
        row for row in popularity_rows
        if row.get("metric") == "wikimedia_pageviews_weekly"
    ]
    metric_labels = ["Цена", "Популярность", "Число предложений"]
    if wikipedia_rows:
        metric_labels.append("Просмотры Wikipedia")

    selected_metric = st.radio(
        "Показатель",
        metric_labels,
        horizontal=True,
        key=f"{chart_key_prefix}_metric",
        label_visibility="collapsed",
    )

    if selected_metric == "Цена":
        rows = get_demo_observations(product["product_id"], "demo_price")
        chart_title = "Условная цена · RUB"
        y_label = "Цена, ₽"
        value_formatter = lambda value: format_price(value, "RUB")
        source_note = "Учебный ряд условных цен, а не история реальных цен продавцов."
    elif selected_metric == "Популярность":
        rows = get_demo_observations(product["product_id"], "demo_interest")
        chart_title = "Условный индекс интереса"
        y_label = "Индекс (0–100)"
        value_formatter = lambda value: f"{value:.1f}"
        source_note = "Синтетический индекс создан только для демонстрации динамики."
    elif selected_metric == "Число предложений":
        rows = get_demo_observations(product["product_id"], "demo_offers")
        chart_title = "Условное количество предложений"
        y_label = "Количество (условно)"
        value_formatter = lambda value: f"{value:.0f}"
        source_note = "Синтетическое число предложений не отражает ассортимент площадок."
    else:
        rows = wikipedia_rows
        chart_title = "Просмотры статьи Wikipedia"
        y_label = "Просмотров за неделю"
        value_formatter = lambda value: f"{value:,.0f}".replace(",", " ")
        source_note = (
            "Реальная публичная статистика просмотров энциклопедической статьи; "
            "это не количество покупателей и не спрос на конкретную модель."
        )
        st.info(source_note)

    chart_df = pd.DataFrame(rows)
    if chart_df.empty:
        st.info("Для выбранного показателя пока нет наблюдений.")
        return

    chart_df = clean_time_series(chart_df, "observed_at", "value")
    if chart_df.empty:
        st.info("Не удалось подготовить временной ряд для графика.")
        return

    chart_df["observed_at"] = pd.to_datetime(chart_df["observed_at"])
    figure = px.line(
        chart_df,
        x="observed_at",
        y="value",
        markers=True,
        labels={"observed_at": "Дата", "value": y_label},
        title=chart_title,
        hover_data={"value": ":,.1f"},
    )
    if selected_metric == "Популярность":
        figure.update_yaxes(range=[0, 100], dtick=20)
    else:
        figure.update_yaxes(rangemode="tozero")
    style_time_series_chart(figure)
    figure.update_layout(height=340, dragmode="pan", showlegend=False)
    st.plotly_chart(
        figure,
        width="stretch",
        key=f"{chart_key_prefix}_single_chart_{selected_metric}",
        config=PLOTLY_CONFIG,
    )
    st.caption(
        source_note
        + " Масштаб — колесо мыши или кнопки на панели; перемещение — перетаскивание."
    )

    values = chart_df["value"].astype(float)
    summary = {
        "Среднее": values.mean(),
        "Медиана": values.median(),
        "Минимум": values.min(),
        "Максимум": values.max(),
    }
    summary_columns = st.columns(5)
    for column, (label, value) in zip(summary_columns[:4], summary.items()):
        column.metric(label, value_formatter(float(value)))
    summary_columns[4].metric("Точек", len(values))
    st.caption(
        f"Период: {chart_df['observed_at'].min():%d.%m.%Y} — "
        f"{chart_df['observed_at'].max():%d.%m.%Y} · "
        f"Медиана рассчитана по {len(values)} недельным наблюдениям."
    )


def show_product_details(product):
    """Показывает модель, датированные снимки предложений и один график."""
    image_path = get_product_image(product["item_name"])
    has_photo = (
        product["product_name"] in PRODUCT_PHOTOS
        or product["item_name"] in PRODUCT_PHOTOS
    )
    image_col, info_col = st.columns([1, 3])

    with image_col:
        if image_path or has_photo:
            render_product_image(product["item_name"], product["product_name"])
        else:
            st.caption("Иллюстрация пока не добавлена")

    with info_col:
        st.subheader(product["product_name"])
        st.caption(
            f"{product['item_name']} · Бренд: {product['brand'] or 'Не указан'} · "
            f"Серия: {product['series'] or 'Не указана'}"
        )
        if product["description"]:
            st.write(product["description"])

        official_url = product.get("official_url")
        if official_url:
            st.markdown(f"[Официальная страница товара]({official_url})")
        else:
            st.caption("Ссылка на официальную страницу пока не добавлена.")

    offers = get_offers(product["product_id"])
    st.markdown("#### Предложения продавцов")

    if offers:
        offer_rows = []
        for offer in offers:
            current_price = offer["current_price"]
            try:
                numeric_price = float(current_price) if current_price is not None else None
            except (TypeError, ValueError):
                numeric_price = None

            offer_rows.append({
                "Продавец": offer["seller"] or "Не указан",
                "Вариант": offer["variant"] or "Не указан",
                "Источник": offer["source_name"] or "Не указан",
                "URL": offer["offer_url"] or "",
                "Цена": current_price,
                "Валюта": (offer["currency"] or "RUB").upper() if numeric_price is not None else None,
                "Числовая цена": numeric_price,
                "Дата наблюдения": offer["price_date"] or "Нет данных",
            })

        currencies = sorted({
            row["Валюта"] for row in offer_rows
            if row["Числовая цена"] is not None
        })
        selected_currency = None
        if currencies:
            if len(currencies) > 1:
                selected_currency = st.selectbox(
                    "Валюта цены",
                    options=currencies,
                    key=f"currency_{product['product_id']}",
                    help="Цены в разных валютах не конвертируются и не сравниваются между собой.",
                )
                st.caption(
                    "Для корректного сравнения выбрана одна валюта. "
                    "Курсовая конвертация не выполняется."
                )
            else:
                selected_currency = currencies[0]
                st.caption(f"Валюта наблюдаемых цен: {selected_currency}")

        visible_offers = [
            row for row in offer_rows
            if (
                selected_currency is None
                or row["Числовая цена"] is None
                or row["Валюта"] == selected_currency
            )
        ]

        variants = sorted({row["Вариант"] for row in visible_offers})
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
                ["Без сортировки", "Сначала дешёвые", "Сначала дорогие"],
                key=f"sort_{product['product_id']}",
            )

        prices = [
            row["Числовая цена"] for row in visible_offers
            if row["Числовая цена"] is not None
        ]
        price_range = None

        if prices and min(prices) < max(prices):
            min_price = float(min(prices))
            max_price = float(max(prices))
            has_fraction = any(abs(value - round(value)) > 0.000001 for value in prices)
            price_range = st.slider(
                f"Диапазон цены ({selected_currency})" if selected_currency else "Диапазон цены",
                min_value=min_price,
                max_value=max_price,
                value=(min_price, max_price),
                step=0.01 if has_fraction else 1.0,
                key=f"price_{product['product_id']}_{selected_currency or 'all'}",
            )

        filtered_offers = []
        for row in visible_offers:
            if (
                selected_variant != "Все варианты"
                and row["Вариант"] != selected_variant
            ):
                continue

            price = row["Числовая цена"]
            if price_range is not None:
                if price is None or not price_range[0] <= price <= price_range[1]:
                    continue

            filtered_offers.append(row)

        if sort_option == "Сначала дешёвые":
            filtered_offers.sort(
                key=lambda row: (
                    row["Числовая цена"] is None,
                    row["Числовая цена"] if row["Числовая цена"] is not None else 0,
                )
            )
        elif sort_option == "Сначала дорогие":
            filtered_offers.sort(
                key=lambda row: (
                    row["Числовая цена"] is None,
                    -(row["Числовая цена"] if row["Числовая цена"] is not None else 0),
                )
            )

        st.caption(
            f"Показано предложений: {len(filtered_offers)} "
            f"из {len(offer_rows)}"
        )

        display_rows = [
            {
                "Продавец": row["Продавец"],
                "Вариант": row["Вариант"],
                "Источник": row["Источник"],
                "Страница предложения": row["URL"],
                "Последняя цена": format_price(row["Цена"], row["Валюта"] or "RUB"),
                "Валюта": row["Валюта"] or "—",
                "Дата наблюдения": row["Дата наблюдения"],
            }
            for row in filtered_offers
        ]

        if display_rows:
            st.dataframe(
                pd.DataFrame(display_rows),
                width="stretch",
                hide_index=True,
                column_config={
                    "Страница предложения": st.column_config.LinkColumn(
                        "Страница предложения",
                        display_text="Открыть источник",
                    )
                },
            )
        else:
            st.info("По выбранным фильтрам предложений нет.")
    else:
        st.info(
            "Для этой модели пока нет наблюдений цен. "
            "Заполните каталог предложений по шаблону и выполните "
            "python -m collectors.catalog_prices путь_к_файлу."
        )

    st.caption(
        "Предложения выше — датированные снимки страниц источников, "
        "а не проверка наличия товара в реальном времени. "
        "Их дата и ссылка сохранены в базе."
    )
    render_showcase_analytics(
        product,
        f"showcase_analytics_{product['product_id']}",
    )


# Заголовок и навигация

# Состояние навигации нужно для переходов с главной страницы.
if "page_navigation_catalog_first" not in st.session_state:
    st.session_state["page_navigation_catalog_first"] = "Обзор"


def navigate_to(page_name):
    st.session_state["page_navigation_catalog_first"] = page_name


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
    key="page_navigation_catalog_first",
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
    st.error(f"Ошибка при чтении базы данных: {error}")
    st.info(
        "Перезапустите приложение и проверьте наличие свободного места "
        "и права на запись в папку data."
    )
    st.stop()


if page == "Обзор":

    st.markdown(
        """
        <section class="hero-panel">
            <div class="hero-label">TrendScope · обзор проекта</div>
            <h1>Интерес к товарам<br>и состояние рыночных предложений</h1>
            <p>
                Ищите коллекционные игрушки и компактную электронику,
                сравнивайте предложения продавцов и изучайте историю цен
                и поискового интереса.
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

    # Главная показывает только десять моделей, для которых подготовлены
    # фото, зафиксированные предложения и отдельные демонстрационные ряды.
    popular_product_specs = []
    popular_products = []
    featured_ids = set()
    for spec in popular_product_specs:
        match = next(
            (
                product for product in products
                if product["item_name"] == spec["item_name"]
                and product["product_name"] == spec["product_name"]
            ),
            None,
        )
        if match is not None:
            popular_products.append((match, spec))
            featured_ids.add(match["product_id"])

    # Дополняем подборку моделями с реальными предложениями и ценами в базе.
    for product in sort_products_by_popularity(products):
        if len(popular_products) >= 10:
            break
        if product["product_id"] in featured_ids or product["offers_count"] <= 0:
            continue
        popular_products.append((product, None))
        featured_ids.add(product["product_id"])

    st.subheader("Популярные товары и рыночные тренды")
    st.caption(
        "Показаны десять моделей с фотографиями и датированными снимками цен. "
        "Графики в карточках — отдельные учебные данные, а не реальные предложения."
    )
    if popular_products:
        for row_start in range(0, len(popular_products), 3):
            popular_columns = st.columns(3)
            for column, (popular_product, spec) in zip(
                popular_columns,
                popular_products[row_start:row_start + 3],
            ):
                with column:
                    with st.container(border=True):
                        render_product_image(
                            popular_product["item_name"],
                            popular_product["product_name"],
                        )
                        st.markdown(f"#### {popular_product['product_name']}")
                        st.caption(popular_product["item_name"])
                        if spec is not None:
                            st.metric(spec["signal"], spec["value"])
                            st.caption(f'{spec["period"]}. {spec["scope"]}')
                        else:
                            st.metric(
                                "Предложений в базе",
                                popular_product["offers_count"],
                            )
                            if popular_product["min_price"] is not None:
                                st.caption(
                                    "Диапазон цен: "
                                    f'{format_price(popular_product["min_price"], popular_product["price_currency"])} — '
                                    f'{format_price(popular_product["max_price"], popular_product["price_currency"])}'
                                )
                            else:
                                st.caption("Цены доступны в карточке товара.")
                        st.button(
                            "Открыть товар →",
                            key=f'overview_popular_{popular_product["product_id"]}',
                            type="primary",
                            on_click=open_product_from_overview,
                            args=(popular_product["product_id"],),
                            width="stretch",
                        )
    else:
        st.info("Популярные модели пока не найдены в каталоге.")

    st.divider()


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
                f"Последние {DEFAULT_RECENT_PERIODS} нед.": (
                    f'{summary["recent_average"]:.1f}'
                ),
                f"Предыдущие {DEFAULT_RECENT_PERIODS} нед.": (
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
        "Предложений продавцов",
        counts["offers"],
        help=(
            "Сколько ценовых предложений внесено в базу. "
            "Для нового каталога цены добавляются вручную."
        ),
    )

    st.caption(
        "Каталог содержит реальные модели и ссылки на страницы производителей. "
        "В стартовую базу добавлены шесть проверенных ценовых наблюдений "
        "из официальных магазинов США в USD; это небольшой пример, а не срез рынка. "
        "Другие цены добавляются вручную с датой, валютой и ссылкой на источник."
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
                width="stretch",
                key="overview_google_trends_chart",
                config=PLOTLY_CONFIG,
            )
            st.caption(
                "Перемещение — зажмите левую кнопку мыши и перетаскивайте график. "
                "Масштаб — колесо мыши или кнопки «+» и «−» на панели. "
                "Сброс — двойной щелчок или кнопка автосброса на панели."
            )

        if overview_summaries:
            st.markdown("#### Сравнение последних недель")
            st.caption(
                f"Среднее за последние {DEFAULT_RECENT_PERIODS} недель "
                f"сравнивается с предыдущими {DEFAULT_RECENT_PERIODS} неделями. "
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
                width="stretch",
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
                width="stretch",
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
                width="stretch",
            )

    st.divider()
    st.subheader("Примеры моделей в каталоге")
    st.caption(
        f'В демонстрационной подборке {len(products)} моделей. '
        "В каталоге доступны поиск, фильтры и карточки этих товаров."
    )

    if products:
        display_rows = []
        for product in products[:10]:
            display_rows.append({
                "Товарная тема": product["item_name"],
                "Модель": product["product_name"],
                "Серия": product["series"] or "Не указана",
                "Предложений": product["offers_count"],
                "Диапазон цены": (
                    f'{format_price(product["min_price"], product["price_currency"])} — '
                    f'{format_price(product["max_price"], product["price_currency"])}'
                    if product["min_price"] is not None
                    else (
                        "Несколько валют"
                        if product["price_currency_count"] > 1
                        else "Нет данных"
                    )
                ),
            })

        st.dataframe(
            pd.DataFrame(display_rows),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("Каталог пока пуст.")

elif page == "Каталог":

    st.markdown('<div class="page-eyebrow">ПОИСК / МОДЕЛИ / ПРЕДЛОЖЕНИЯ</div>', unsafe_allow_html=True)
    st.title("Каталог товаров")
    st.caption(
        "Ищите небольшие игрушки, коллекционные товары и компактную электронику. "
        "Откройте карточку, чтобы посмотреть источник и сравнить предложения."
    )

    series_options = sorted({p["series"] for p in products if p["series"]})
    category_options = sorted({p["category"] for p in products if p["category"]})
    available_price_currencies = get_price_currencies()

    with st.container(border=True):
        st.markdown("#### Найдите товар")
        search = st.text_input(
            "Поиск по названию, бренду, серии или описанию",
            placeholder="Например: Labubu, Logitech, NeeDoh, REDMI Buds…",
            key="catalog_search",
            help="Ищет по товарной теме, модели, бренду, серии, категории и описанию.",
        )
        st.caption("Можно вводить название на русском или английском: Xiaomi, blind box, антистресс.")
        filter_col1, filter_col2, filter_col3 = st.columns([1.25, 1.25, 1])
        with filter_col1:
            selected_category = st.selectbox(
                "Категория",
                ["Все категории"] + category_options,
                key="catalog_category",
            )
        with filter_col2:
            selected_series = st.selectbox(
                "Серия",
                ["Все серии"] + series_options,
                key="catalog_series",
            )
        with filter_col3:
            selected_catalog_currency = st.selectbox(
                "Валюта цены",
                ["Все валюты"] + available_price_currencies,
                key="catalog_price_currency",
                help="Цены в разных валютах не конвертируются и не сравниваются.",
            )

    only_with_offers = st.checkbox(
        "Показывать только модели с ценовыми предложениями",
        key="catalog_only_with_offers",
        help="Скрывает модели, для которых пока не внесены предложения продавцов.",
    )

    catalog_products = get_products(
        None if selected_catalog_currency == "Все валюты"
        else selected_catalog_currency
    )

    search_query = " ".join(search.strip().casefold().split())
    filtered = filter_catalog_products(
        catalog_products,
        query=search_query,
        selected_series=selected_series,
        selected_category=selected_category,
        only_with_offers=only_with_offers,
    )

    sort_col, page_size_col = st.columns([1.4, 1])
    with sort_col:
        sort_option = st.selectbox(
            "Сортировка",
            [
                "Сначала популярные",
                "По названию",
                "Больше предложений",
                "Сначала ниже цена",
            ],
            key="catalog_sort",
        )
    with page_size_col:
        page_size_label = st.selectbox(
            "Сколько товаров показывать",
            ["12 карточек", "24 карточки", "48 карточек", "Все товары"],
            index=1,
            key="catalog_page_size",
            help="Выберите «Все товары», чтобы вывести весь каталог одним списком.",
        )

    if sort_option == "Сначала популярные":
        filtered = sort_products_by_popularity(filtered)
    elif sort_option == "Больше предложений":
        filtered.sort(key=lambda product: product["offers_count"], reverse=True)
    elif sort_option == "Сначала ниже цена":
        if selected_catalog_currency == "Все валюты":
            st.warning(
                "Чтобы сравнивать цены корректно, выберите конкретную валюту "
                "в фильтре «Валюта цены»."
            )
            filtered.sort(
                key=lambda product: (
                    product["item_name"].casefold(),
                    product["product_name"].casefold(),
                )
            )
        else:
            filtered.sort(
                key=lambda product: (
                    product["min_price"] is None,
                    product["min_price"] if product["min_price"] is not None else float("inf"),
                )
            )
    else:
        filtered.sort(
            key=lambda product: (
                product["item_name"].casefold(),
                product["product_name"].casefold(),
            )
        )

    visible_offer_total = sum(product["offers_count"] for product in filtered)
    st.markdown(
        f"**Найдено моделей: {len(filtered)}** из {len(products)} · "
        f"**ценовых предложений: {visible_offer_total}**"
    )

    page_size = (
        {"12 карточек": 12, "24 карточки": 24, "48 карточек": 48}.get(
            page_size_label, max(len(filtered), 1)
        )
    )
    page_count = max(1, ceil(len(filtered) / page_size))
    filter_signature = (
        search_query,
        selected_series,
        selected_category,
        selected_catalog_currency,
        sort_option,
        only_with_offers,
        page_size_label,
    )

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
            width="stretch",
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
            width="stretch",
        ):
            st.session_state["catalog_page"] = current_page + 1
            st.rerun()

    visible_products = filtered[
        current_page * page_size:(current_page + 1) * page_size
    ]

    valid_product_ids = [p["product_id"] for p in filtered]
    selected_product_id = st.session_state.get("catalog_selected_product_id")
    if selected_product_id not in valid_product_ids:
        selected_product_id = None
        st.session_state["catalog_selected_product_id"] = None

    if selected_product_id is not None:
        selected_product = next(
            p for p in filtered if p["product_id"] == selected_product_id
        )
        st.subheader("Карточка товара")
        st.button(
            "Закрыть карточку",
            key="catalog_close_product_detail",
            on_click=lambda: st.session_state.update({"catalog_selected_product_id": None}),
        )
        show_product_details(selected_product)
        st.divider()

    if visible_products:
        st.markdown(
            "### Все товары каталога"
            if page_size_label == "Все товары"
            else "### Товары каталога"
        )
        st.caption(
            "Сортировка «Сначала популярные» поднимает наверх темы с "
            "публичными рыночными сигналами и фактическими рядами интереса. "
            "Чтобы посмотреть графики и историю цен, откройте карточку товара."
        )

        for row_start in range(0, len(visible_products), 3):
            card_columns = st.columns(3)

            for offset, product in enumerate(visible_products[row_start:row_start + 3]):
                with card_columns[offset]:
                    with st.container(border=True):
                        render_product_image(product["item_name"], product["product_name"])

                        st.markdown(f"#### {product['product_name']}")
                        st.caption(
                            f"{product['item_name']} · "
                            f"{product['brand'] or 'Бренд не указан'} · "
                            f"{product['series'] or 'Серия не указана'}"
                        )

                        st.markdown(
                            f"**Предложений в базе:** {product['offers_count']}"
                        )

                        if product["min_price"] is not None:
                            st.caption(
                                f"Цена: {format_price(product['min_price'], product['price_currency'])} — "
                                f"{format_price(product['max_price'], product['price_currency'])}"
                            )
                        elif product["price_currency_count"] > 1:
                            st.caption("Есть цены в нескольких валютах")
                        else:
                            st.caption("Пока нет ценовых наблюдений")

                        st.button(
                            "Открыть карточку →",
                            key=f"catalog_open_{product['product_id']}",
                            type="primary",
                            on_click=select_catalog_product,
                            args=(product["product_id"],),
                            width="stretch",
                        )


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
        priced_offers = [
            offer for offer in offers
            if offer["current_price"] is not None
        ]
        currencies = sorted({
            (offer["currency"] or "RUB").upper()
            for offer in priced_offers
        })

        st.subheader("Статистика последних наблюдений цен")
        if currencies:
            if len(currencies) > 1:
                selected_price_currency = st.selectbox(
                    "Валюта для расчёта",
                    options=currencies,
                    key=f"analytics_currency_{selected_id}",
                    help="Статистика рассчитывается отдельно для каждой валюты. Конвертация не производится.",
                )
                st.caption(
                    "В базе есть цены в нескольких валютах. "
                    "Показатели ниже рассчитаны только для выбранной валюты."
                )
            else:
                selected_price_currency = currencies[0]
                st.caption(f"Валюта наблюдаемых цен: {selected_price_currency}")

            current_prices = [
                offer["current_price"]
                for offer in priced_offers
                if (offer["currency"] or "RUB").upper() == selected_price_currency
            ]
            price_stats = calculate_price_statistics(current_prices)
        else:
            selected_price_currency = "RUB"
            price_stats = None

        if price_stats:
            col1, col2, col3 = st.columns(3)
            col1.metric("Средняя цена", format_price(price_stats["mean"], selected_price_currency))
            col2.metric("Медианная цена", format_price(price_stats["median"], selected_price_currency))
            col3.metric("Минимальная цена", format_price(price_stats["min"], selected_price_currency))

            if price_stats["count"] >= 2:
                col4, col5, col6 = st.columns(3)
                col4.metric("Максимальная цена", format_price(price_stats["max"], selected_price_currency))
                col5.metric(
                    "Дисперсия",
                    f'{price_stats["variance"]:,.2f}'.replace(",", " "),
                )
                col6.metric(
                    "Стандартное отклонение",
                    format_price(price_stats["std_dev"], selected_price_currency),
                )
            else:
                st.metric("Максимальная цена", format_price(price_stats["max"], selected_price_currency))
                st.info(
                    "Есть только одно ценовое наблюдение. Среднее и медиана "
                    "совпадают с ним; дисперсия и стандартное отклонение "
                    "не показываются, поскольку разброс по одной точке оценить нельзя."
                )

            st.caption(
                f'Статистика рассчитана по {price_stats["count"]} последним '
                f'ценам активных предложений в {selected_price_currency}.'
            )
        else:
            st.info("Недостаточно данных для расчёта ценовой статистики.")

        st.divider()
        history = get_price_history(selected_id)
        st.subheader("История цен")

        if history:
            render_price_history(history, f"analytics_price_chart_{selected_id}")
        else:
            st.info("История цен пока отсутствует.")
    else:
        st.info("В каталоге пока нет моделей для анализа цен.")

    st.divider()
    st.subheader("Популярность и рыночные индикаторы")

    popularity_sources = get_popularity_sources()

    if not popularity_sources:
        st.info("Публичные наблюдения популярности пока отсутствуют.")
    else:
        source_ids = [source["id"] for source in popularity_sources]
        selected_source_id = st.selectbox(
            "Набор данных",
            options=source_ids,
            format_func=lambda source_id: next(
                f'{source["name"]} · {metric_display_name(source["metric"])}'
                for source in popularity_sources
                if source["id"] == source_id
            ),
            key="popularity_source",
            help="Выбирайте отдельную метрику и её первичный источник: Google Trends, Wordstat, Ozon, Wildberries или Avito.",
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
                "для показа интерфейса. Это не реальные замеры популярности."
            )
        elif selected_metric == "interest_index":
            st.info(
                "Фактическая выгрузка Google Trends. Индекс отражает "
                "относительный поисковый интерес, а не покупки или продажи."
            )
        else:
            st.info(
                f"Публичный рыночный показатель. Единица измерения: {selected_unit}. "
                "Это отдельная метрика, не индекс Google Trends. "
                "Смысл и период указаны в описании источника."
            )
        st.caption(selected_source["description"])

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
                '<div class="chart-guide"><b>Масштаб и управление:</b> перемещение — зажмите левую кнопку мыши и перетаскивайте график. Масштаб — колесо мыши или кнопки «+» и «−» на панели. Кнопка «Сбросить приближение» возвращает исходный масштаб. Период отображения выбирается над графиком.</div>',
                unsafe_allow_html=True,
            )

            if selected_names:
                comparison_df = chart_df[
                    chart_df["item_name"].isin(selected_names)
                ]

                if selected_metric in ("interest_index", "illustrative_interest_index"):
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
                else:
                    comparison_fig = px.bar(
                        comparison_df,
                        x="item_name",
                        y="value",
                        color="item_name",
                        hover_data=["observed_at"],
                        labels={
                            "item_name": "Товарная тема",
                            "value": selected_unit,
                        },
                        title=metric_display_name(selected_metric),
                    )
                    comparison_fig.update_yaxes(
                        title=selected_unit,
                        rangemode="tozero",
                    )
                    comparison_fig.update_layout(showlegend=False)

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
                    width="stretch",
                    key=f"comparison_chart_{selected_source_id}_{compare_reset_count}",
                    config=PLOTLY_CONFIG,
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

            summary = (
                calculate_popularity_summary(
                    full_item_df[["value", "observed_at"]].to_dict("records"),
                    recent_periods=DEFAULT_RECENT_PERIODS,
                )
                if selected_metric in ("interest_index", "illustrative_interest_index")
                else None
            )

            is_index_metric = selected_metric in (
                "interest_index",
                "illustrative_interest_index",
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
                    f"Средний индекс за последние {DEFAULT_RECENT_PERIODS} недель",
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
                        f"Сравнение с предыдущими {DEFAULT_RECENT_PERIODS} неделями",
                        "Недостаточно данных",
                    )

                st.caption(
                    f'Максимум зафиксирован {summary["peak_date"]}. '
                    f'Последнее наблюдение: {summary["last_date"]}. '
                    "Сводные показатели рассчитаны по всей истории и не "
                    "меняются при приближении графика."
                )
            elif not full_item_df.empty:
                latest_observation = full_item_df.iloc[-1]
                st.metric(
                    metric_display_name(selected_metric),
                    f'{float(latest_observation["value"]):,.1f} {selected_unit}',
                )
                st.caption(
                    f'Дата показателя: {latest_observation["observed_at"].date()}. '
                    "Это опубликованный рыночный показатель, а не индекс Google Trends."
                )

            if not visible_item_df.empty:
                visible_has_multiple_dates = has_multiple_observation_dates(
                    visible_item_df[["observed_at"]].to_dict("records")
                )
                total_has_multiple_dates = has_multiple_observation_dates(
                    full_item_df[["observed_at"]].to_dict("records")
                )

                if is_index_metric:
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

                    visible_peak = (
                        visible_item_df[
                            visible_item_df["observed_at"]
                            == pd.to_datetime(summary["peak_date"])
                        ]
                        if summary
                        else visible_item_df.iloc[0:0]
                    )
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
                                line=dict(color="#FFFFFF", width=1.5),
                            ),
                            name="Максимум",
                        )
                elif visible_has_multiple_dates:
                    item_fig = px.line(
                        visible_item_df,
                        x="observed_at",
                        y="value",
                        markers=True,
                        labels={
                            "observed_at": "Дата",
                            "value": selected_unit,
                        },
                        title=f'Динамика показателя: {selected_item["name"]}',
                    )
                    item_fig.update_yaxes(
                        title=selected_unit,
                        rangemode="tozero",
                    )
                else:
                    item_fig = px.bar(
                        visible_item_df,
                        x="observed_at",
                        y="value",
                        labels={
                            "observed_at": "Дата публикации",
                            "value": selected_unit,
                        },
                        title=f'Опубликованное значение: {selected_item["name"]}',
                    )
                    item_fig.update_yaxes(
                        title=selected_unit,
                        rangemode="tozero",
                    )
                    if not total_has_multiple_dates:
                        st.caption(
                            "У этого источника пока только одно наблюдение. "
                            "Столбец показывает опубликованное изменение за указанный период; "
                            "для графика динамики нужны значения за несколько дат."
                        )
                    else:
                        st.caption(
                            "В выбранном интервале осталось одно наблюдение. "
                            "Расширьте период графика, чтобы увидеть динамику."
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
                    width="stretch",
                    key=f"detail_chart_{selected_source_id}_{selected_item_id}_{detail_reset_count}",
                    config=PLOTLY_CONFIG,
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
            elif selected_metric == "interest_index":
                st.info(
                    "Google Trends показывает относительный интерес к поисковому "
                    "запросу внутри выбранной выгрузки. Он не означает количество "
                    "запросов, продаж или покупок. Сравнивайте выгрузки только "
                    "при совпадающих параметрах региона, периода, категории "
                    "и набора поисковых запросов."
                )
            else:
                st.info(
                    f"Источник: {selected_source['name']}. Единица измерения: "
                    f"{selected_unit}. Эти значения нельзя объединять с "
                    "Google Trends или напрямую трактовать как число продаж."
                )
        else:
            st.info("В выбранном наборе пока нет данных для построения графиков.")
