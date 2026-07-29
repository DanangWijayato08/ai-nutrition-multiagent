"""Shared Streamlit UI components for the redesigned application."""

from __future__ import annotations

import html
from typing import Any, Dict

import streamlit as st

from services.food_utils import food_emoji, infer_food_category
from services.meal_processing import MEAL_ORDER


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Outfit:wght@400;600;700;800&display=swap');
        :root {
            --mint:          #16a37a;
            --mint-dark:     #0d8562;
            --mint-soft:     #e4f7f0;
            --mint-glow:     rgba(22,163,122,.18);
            --white:         #ffffff;
            --ink:           #14201d;
            --ink-soft:      #2e3d39;
            --muted:         #647770;
            --line:          #d8ece5;
            --warning:       #f59e0b;
            --danger:        #ef4444;
            --shadow-sm:     0 2px 8px rgba(14,60,46,.08);
            --shadow-md:     0 8px 24px rgba(14,60,46,.12);
            --shadow-lg:     0 20px 50px rgba(14,60,46,.16);
            --radius-sm:     10px;
            --radius-md:     16px;
            --radius-lg:     24px;
            --radius-xl:     32px;
            --transition:    all .22s cubic-bezier(.4,0,.2,1);
        }
        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        .stApp {
            background: linear-gradient(145deg, #e8f7f0 0%, #f5fcf9 40%, #eaf4f0 100%);
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #ffffff 0%, #f5fcf9 100%);
            border-right: 1px solid var(--line);
            box-shadow: 2px 0 16px rgba(14,60,46,.06);
        }
        [data-testid="stSidebarNav"]::before {
            content: "🥗  Precision AI Nutrition";
            display: block;
            font-family: 'Outfit', sans-serif;
            font-size: 1rem;
            font-weight: 800;
            color: var(--mint-dark);
            padding: .6rem .9rem 1.2rem;
            letter-spacing: -.01em;
        }
        [data-testid="stSidebarNav"] a {
            border-radius: var(--radius-sm) !important;
            margin: .1rem .35rem !important;
            transition: var(--transition) !important;
        }
        [data-testid="stSidebarNav"] a:hover {
            background: var(--mint-soft) !important;
            color: var(--mint-dark) !important;
        }
        .block-container { max-width: 1260px; padding-top: 1.6rem; padding-bottom: 4rem; }
        h1 { font-family: 'Outfit', sans-serif; color: var(--ink); letter-spacing: -.03em; }
        h2, h3 { color: var(--ink); letter-spacing: -.02em; }
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(16px); }
            to   { opacity: 1; transform: translateY(0); }
        }
        .animate-in { animation: fadeInUp .4s ease both; }
        .hero {
            border-radius: var(--radius-xl);
            padding: 2.8rem 3rem;
            color: white;
            background:
                radial-gradient(circle at 88% 12%, rgba(255,255,255,.2), transparent 26%),
                radial-gradient(circle at 8% 88%, rgba(0,0,0,.1), transparent 28%),
                linear-gradient(125deg, #083e2d 0%, #16a37a 55%, #1dc98e 100%);
            box-shadow: var(--shadow-lg), inset 0 1px 0 rgba(255,255,255,.15);
            margin-bottom: 1.6rem;
            position: relative;
            overflow: hidden;
        }
        .hero::before {
            content: "";
            position: absolute; inset: 0;
            background: radial-gradient(ellipse at 70% 50%, rgba(255,255,255,.06) 0%, transparent 60%);
            pointer-events: none;
        }
        .hero h1 {
            color: white; font-family: 'Outfit', sans-serif;
            font-size: clamp(2rem, 5vw, 3.4rem); font-weight: 800;
            line-height: 1.06; margin: 0; letter-spacing: -.04em; position: relative;
        }
        .hero p {
            color: rgba(255,255,255,.84); font-size: 1.04rem;
            max-width: 700px; margin-top: .9rem; line-height: 1.65; position: relative;
        }
        .eyebrow {
            text-transform: uppercase; letter-spacing: .14em; font-size: .7rem;
            font-weight: 800; color: rgba(255,255,255,.68); margin-bottom: .5rem;
            display: block; position: relative;
        }
        .hero-badge {
            display: inline-flex; align-items: center; gap: .35rem;
            background: rgba(255,255,255,.18); border: 1px solid rgba(255,255,255,.25);
            border-radius: 999px; padding: .3rem .8rem; font-size: .78rem;
            font-weight: 700; color: white; margin-top: 1.2rem; position: relative;
        }
        .feature-card {
            background: var(--white); border: 1px solid var(--line);
            border-radius: var(--radius-lg); box-shadow: var(--shadow-sm);
            padding: 1.5rem 1.4rem; min-height: 175px;
            transition: var(--transition); position: relative;
            overflow: hidden; animation: fadeInUp .4s ease both;
        }
        .feature-card::before {
            content: ""; position: absolute; top: 0; left: 0; right: 0;
            height: 3px; background: linear-gradient(90deg, var(--mint), #1dc98e);
            opacity: 0; transition: var(--transition);
        }
        .feature-card:hover { transform: translateY(-5px); box-shadow: var(--shadow-lg); border-color: var(--mint-soft); }
        .feature-card:hover::before { opacity: 1; }
        .feature-icon { font-size: 2.2rem; margin-bottom: .6rem; display: block; }
        .feature-title { font-weight: 800; font-size: 1rem; color: var(--ink); letter-spacing: -.01em; }
        .feature-copy { color: var(--muted); font-size: .875rem; margin-top: .4rem; line-height: 1.6; }
        .metric-card {
            background: var(--white); border: 1px solid var(--line);
            border-radius: var(--radius-md); box-shadow: var(--shadow-sm);
            padding: 1.1rem 1.2rem; transition: var(--transition);
            animation: fadeInUp .35s ease both;
        }
        .metric-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); }
        .metric-icon { font-size: 1.4rem; margin-bottom: .3rem; display: block; }
        .metric-label { color: var(--muted); font-size: .72rem; font-weight: 700; text-transform: uppercase; letter-spacing: .06em; }
        .metric-value { color: var(--ink); font-family: 'Outfit', sans-serif; font-size: 1.55rem; font-weight: 800; margin-top: .2rem; letter-spacing: -.02em; }
        .metric-note { color: var(--muted); font-size: .76rem; margin-top: .22rem; font-weight: 500; }
        .meal-card {
            background: var(--white); border: 1px solid var(--line);
            border-radius: var(--radius-md); box-shadow: var(--shadow-sm);
            overflow: hidden; height: 100%; transition: var(--transition);
            animation: fadeInUp .4s ease both;
        }
        .meal-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-md); border-color: rgba(22,163,122,.3); }
        .meal-visual { height: 110px; display: flex; align-items: center; justify-content: center; font-size: 3.6rem; }
        .meal-visual.cat-protein      { background: linear-gradient(135deg, #fff0e8, #ffd6b8); }
        .meal-visual.cat-carbohydrate { background: linear-gradient(135deg, #fefce8, #fde68a); }
        .meal-visual.cat-vegetable    { background: linear-gradient(135deg, #ecfdf5, #a7f3d0); }
        .meal-visual.cat-fruit        { background: linear-gradient(135deg, #fdf2f8, #f9a8d4); }
        .meal-visual.cat-beverage     { background: linear-gradient(135deg, #eff6ff, #bfdbfe); }
        .meal-visual.cat-other        { background: linear-gradient(135deg, #f5f5f4, #d6d3d1); }
        .meal-body { padding: .9rem; }
        .meal-name { font-weight: 700; color: var(--ink); font-size: .9rem; min-height: 2.6em; line-height: 1.4; }
        .meal-stats { color: var(--muted); font-size: .78rem; line-height: 1.65; margin-top: .4rem; }
        .meal-stats span { font-weight: 600; color: var(--ink-soft); }
        .price-pill {
            display: inline-flex; align-items: center; gap: .25rem;
            background: var(--mint-soft); color: var(--mint-dark);
            border-radius: 999px; padding: .26rem .65rem; font-size: .74rem;
            font-weight: 800; margin-top: .6rem; border: 1px solid rgba(22,163,122,.2);
        }
        .meal-tab-summary {
            display: flex; gap: .6rem; align-items: center; flex-wrap: wrap;
            background: var(--mint-soft); border: 1px solid rgba(22,163,122,.2);
            border-radius: var(--radius-sm); padding: .55rem 1rem;
            margin-bottom: 1rem; font-size: .82rem; font-weight: 600; color: var(--mint-dark);
        }
        .meal-tab-summary .dot { color: var(--line); }
        .status-good {
            background: linear-gradient(135deg, #ecfdf5, #d1fae5); color: #065f46;
            border: 1px solid #6ee7b7; border-radius: var(--radius-md);
            padding: .95rem 1.2rem; display: flex; align-items: flex-start;
            gap: .7rem; animation: fadeInUp .3s ease both;
        }
        .status-warn {
            background: linear-gradient(135deg, #fffbeb, #fef3c7); color: #92400e;
            border: 1px solid #fcd34d; border-radius: var(--radius-md);
            padding: .95rem 1.2rem; display: flex; align-items: flex-start;
            gap: .7rem; animation: fadeInUp .3s ease both;
        }
        .status-icon { font-size: 1.4rem; flex-shrink: 0; }
        .status-body b { display: block; font-size: .95rem; margin-bottom: .2rem; }
        .section-caption { color: var(--muted); font-size: .88rem; margin-top: -.4rem; margin-bottom: 1rem; }
        div[data-testid="stForm"] {
            background: rgba(255,255,255,.88); border: 1px solid var(--line);
            border-radius: var(--radius-xl); padding: 1.2rem 1.4rem; box-shadow: var(--shadow-sm);
        }
        div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
            border-radius: var(--radius-sm) !important; font-weight: 700 !important;
            transition: var(--transition) !important; border: 1px solid var(--mint-dark) !important;
        }
        div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
            transform: translateY(-1px) !important; box-shadow: 0 6px 18px var(--mint-glow) !important;
        }
        div.stButton > button[kind="primary"], div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: linear-gradient(90deg, #0d8562, #16a37a) !important; color: white !important;
        }
        [data-testid="stChatMessage"] {
            background: rgba(255,255,255,.88); border: 1px solid var(--line);
            border-radius: var(--radius-md); box-shadow: var(--shadow-sm); transition: var(--transition);
        }
        [data-testid="stChatMessage"]:hover { box-shadow: var(--shadow-md); }
        .budget-bar-wrap { background: var(--line); border-radius: 999px; height: 10px; overflow: hidden; margin: .6rem 0 .3rem; }
        .budget-bar-fill { height: 100%; border-radius: 999px; transition: width .6s cubic-bezier(.4,0,.2,1); }
        .budget-bar-fill.ok   { background: linear-gradient(90deg, var(--mint), #1dc98e); }
        .budget-bar-fill.over { background: linear-gradient(90deg, var(--warning), var(--danger)); }
        .budget-pct { font-size: .8rem; font-weight: 700; }
        .budget-pct.ok   { color: var(--mint-dark); }
        .budget-pct.over { color: var(--danger); }
        .step-row { display: flex; align-items: center; gap: .5rem; margin-bottom: .35rem; }
        .step-badge {
            background: var(--mint); color: white; border-radius: 999px;
            width: 22px; height: 22px; display: inline-flex; align-items: center;
            justify-content: center; font-size: .68rem; font-weight: 800; flex-shrink: 0;
        }
        .step-label { font-size: .76rem; font-weight: 700; text-transform: uppercase; letter-spacing: .07em; color: var(--muted); }
        .small-muted { color: var(--muted); font-size: .82rem; }
        .panel-card { background: var(--white); border: 1px solid var(--line); border-radius: var(--radius-md); box-shadow: var(--shadow-sm); padding: 1.2rem 1.4rem; }
        .divider-label { display: flex; align-items: center; gap: .6rem; color: var(--muted); font-size: .74rem; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; margin: .5rem 0; }
        .divider-label::before, .divider-label::after { content: ""; flex: 1; height: 1px; background: var(--line); }

        /* ── KV Info Table ── */
        .kv-table { display: table; width: 100%; border-collapse: collapse; }
        .kv-row {
            display: table-row;
            border-bottom: 1px solid var(--line);
        }
        .kv-row:last-child { border-bottom: none; }
        .kv-key, .kv-val {
            display: table-cell;
            padding: .52rem .1rem;
            font-size: .875rem;
            vertical-align: middle;
            line-height: 1.4;
        }
        .kv-key {
            color: var(--muted);
            font-weight: 600;
            width: 50%;
            padding-right: .8rem;
        }
        .kv-val {
            color: var(--ink);
            font-weight: 700;
            text-align: right;
        }
        .kv-val.badge-ok   { color: var(--mint-dark); }
        .kv-val.badge-warn { color: var(--danger); }
        /* info-box inside panel-card */
        .info-section-title {
            font-size: .72rem; font-weight: 800; text-transform: uppercase;
            letter-spacing: .08em; color: var(--muted); margin-bottom: .5rem;
        }
        /* Nutrition mini metrics grid */
        .nutri-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .5rem; margin-top: .2rem; }
        .nutri-cell {
            background: var(--cream); border: 1px solid var(--line);
            border-radius: var(--radius-sm); padding: .55rem .7rem;
        }
        .nutri-cell-label { font-size: .7rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }
        .nutri-cell-value { font-size: 1.05rem; font-weight: 800; color: var(--ink); font-family: 'Outfit', sans-serif; margin-top: .1rem; }

        /* ── Streamlit dataframe refinements ── */
        [data-testid="stDataFrame"] {
            border-radius: var(--radius-md) !important;
            overflow: hidden;
            border: 1px solid var(--line) !important;
            box-shadow: var(--shadow-sm);
        }
        [data-testid="stDataFrame"] thead th {
            background: var(--mint-soft) !important;
            color: var(--mint-dark) !important;
            font-weight: 700 !important;
            font-size: .76rem !important;
            text-transform: uppercase !important;
            letter-spacing: .05em !important;
        }
        [data-testid="stDataFrame"] tbody tr:hover {
            background: var(--cream) !important;
        }
        /* ── Expander ── */
        [data-testid="stExpander"] {
            border: 1px solid var(--line) !important;
            border-radius: var(--radius-md) !important;
            box-shadow: var(--shadow-sm);
        }
        /* ── Download button ── */
        [data-testid="stDownloadButton"] > button {
            border-radius: var(--radius-sm) !important;
            border: 1px solid var(--line) !important;
            font-weight: 600 !important;
            transition: var(--transition) !important;
        }
        [data-testid="stDownloadButton"] > button:hover {
            border-color: var(--mint-dark) !important;
            background: var(--mint-soft) !important;
            color: var(--mint-dark) !important;
            transform: translateY(-1px) !important;
        }
        /* ── Info / Warning / Success ST boxes ── */
        [data-testid="stAlert"] {
            border-radius: var(--radius-md) !important;
            border: none !important;
            font-size: .88rem !important;
        }
        /* ── Page link buttons ── */
        [data-testid="stPageLink"] a {
            border-radius: var(--radius-sm) !important;
            border: 1.5px solid var(--line) !important;
            font-weight: 600 !important;
            transition: var(--transition) !important;
        }
        [data-testid="stPageLink"] a:hover {
            border-color: var(--mint) !important;
            background: var(--mint-soft) !important;
            color: var(--mint-dark) !important;
        }
        /* ── Tabs ── */
        [data-testid="stTabs"] [role="tab"] {
            font-weight: 600 !important;
            font-size: .875rem !important;
            border-radius: var(--radius-sm) var(--radius-sm) 0 0 !important;
            transition: var(--transition) !important;
        }
        [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
            color: var(--mint-dark) !important;
        }
        /* ── Spinner ── */
        [data-testid="stSpinner"] { color: var(--mint) !important; }
        /* ── Progress bar (native) ── */
        [data-testid="stProgress"] > div > div {
            background: linear-gradient(90deg, var(--mint), #1dc98e) !important;
            border-radius: 999px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_rupiah(value) -> str:
    if value is None:
        return "\u2014"
    return "Rp{:,.0f}".format(float(value)).replace(",", ".")


def metric_card(label: str, value: str, note: str = "", icon: str = "") -> None:
    icon_html = f'<span class="metric-icon">{icon}</span>' if icon else ""
    st.markdown(
        f"""
        <div class="metric-card">
            {icon_html}
            <div class="metric-label">{html.escape(label)}</div>
            <div class="metric-value">{html.escape(value)}</div>
            <div class="metric-note">{html.escape(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def feature_card(icon: str, title: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="feature-card">
            <span class="feature-icon">{icon}</span>
            <div class="feature-title">{html.escape(title)}</div>
            <div class="feature-copy">{html.escape(copy)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )




def kv_table(rows: list[tuple[str, str]], badges: dict[str, str] | None = None) -> None:
    """Render a styled key-value table. badges maps value strings to CSS class suffix."""
    badges = badges or {}
    rows_html = ""
    for key, val in rows:
        val_class = ""
        for pattern, css in badges.items():
            if pattern.lower() in str(val).lower():
                val_class = f" {css}"
                break
        rows_html += (
            f'<div class="kv-row">'
            f'<span class="kv-key">{html.escape(str(key))}</span>'
            f'<span class="kv-val{val_class}">{html.escape(str(val))}</span>'
            f"</div>"
        )
    st.markdown(
        f'<div class="kv-table">{rows_html}</div>',
        unsafe_allow_html=True,
    )


def nutri_grid(cells: list[tuple[str, str]]) -> None:
    """Render a 2-column mini metric grid for nutrition stats."""
    cells_html = ""
    for label, value in cells:
        cells_html += (
            f'<div class="nutri-cell">'
            f'<div class="nutri-cell-label">{html.escape(label)}</div>'
            f'<div class="nutri-cell-value">{html.escape(value)}</div>'
            f"</div>"
        )
    st.markdown(
        f'<div class="nutri-grid">{cells_html}</div>',
        unsafe_allow_html=True,
    )

def food_card(item: Dict[str, Any]) -> None:
    name = str(item.get("food_name", "Food"))
    category = item.get("category") or infer_food_category(item)
    emoji = food_emoji(name)
    st.markdown(
        f"""
        <div class="meal-card">
            <div class="meal-visual cat-{html.escape(str(category))}">{emoji}</div>
            <div class="meal-body">
                <div class="meal-name">{html.escape(name)}</div>
                <div class="meal-stats">
                    <span>{float(item.get('estimated_calories', 0)):.0f} kkal</span> &middot;
                    <span>{float(item.get('estimated_protein', 0)):.1f}g</span> protein<br>
                    {float(item.get('estimated_carbohydrate', 0)):.1f}g karbo &middot;
                    {float(item.get('estimated_lemak', 0)):.1f}g lemak<br>
                    Porsi: {html.escape(str(item.get('portion', '1 porsi')))}
                </div>
                <div class="price-pill">&#x1F4B0; {format_rupiah(item.get('estimated_price_idr', 0))}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_meals(meals: Dict[str, Dict[str, Any]]) -> None:
    tabs = st.tabs([meals.get(name, {}).get("label", name.title()) for name in MEAL_ORDER])
    for tab, meal_name in zip(tabs, MEAL_ORDER):
        with tab:
            meal = meals.get(meal_name, {})
            totals = meal.get("totals", {})
            cal = float(totals.get("calories", 0))
            prot = float(totals.get("protein", 0))
            price = totals.get("price_idr", 0)
            st.markdown(
                f"""
                <div class="meal-tab-summary">
                    &#x1F525; <b>{cal:.0f} kkal</b>
                    <span class="dot">&middot;</span>
                    &#x1F4AA; {prot:.1f} g protein
                    <span class="dot">&middot;</span>
                    &#x1F4B0; {format_rupiah(price)}
                </div>
                """,
                unsafe_allow_html=True,
            )
            items = meal.get("food_list", [])
            if not items:
                st.info("Belum ada makanan pada waktu makan ini.")
                continue
            columns = st.columns(min(3, len(items)))
            for index, item in enumerate(items):
                with columns[index % len(columns)]:
                    food_card(item)
