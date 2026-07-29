from __future__ import annotations

from pathlib import Path
import sys
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st

from app.ui import format_rupiah, metric_card, kv_table
from services.meal_processing import MEAL_ORDER
from services.price_cache import PriceCache
from services.recommendation_store import RecommendationStore


@st.cache_resource
def load_store() -> RecommendationStore:
    return RecommendationStore()


@st.cache_resource
def load_price_cache() -> PriceCache:
    return PriceCache()


store = load_store()
price_cache = load_price_cache()


# ── Helpers ───────────────────────────────────────────────────────────────────
def _fmt_goal(raw: str) -> str:
    return raw.replace("_", " ").title()


def _fmt_source(raw: str) -> str:
    MAP = {
        "gemini":             "✨ Gemini AI",
        "fallback_heuristic": "📐 Heuristik",
        "cache":              "💾 Cache",
        "fallback_no_api":    "📐 Heuristik",
    }
    return MAP.get(raw, raw.replace("_", " ").title())


def _fmt_confidence(raw: str) -> str:
    MAP = {"high": "🟢 Tinggi", "medium": "🟡 Sedang", "low": "🔴 Rendah"}
    return MAP.get(raw.lower(), raw.title())


def _fmt_ts(iso_str: str) -> str:
    """Convert ISO 8601 to locale-friendly format."""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        local = dt.astimezone()
        return local.strftime("%d %b %Y  %H:%M")
    except Exception:
        return iso_str[:16]


# ── Page Header ───────────────────────────────────────────────────────────────
st.title("&#x1F4B0;  Dasbor Anggaran Pintar")
st.markdown(
    '<div class="section-caption">'
    'Halaman ini membaca hasil dan cache yang sudah ada. '
    'Tidak ada pemanggilan Gemini saat filter atau tabel dibuka.'
    '</div>',
    unsafe_allow_html=True,
)

# ── Guard ─────────────────────────────────────────────────────────────────────
result = st.session_state.get("recommendation_result") or store.latest()
if not result:
    st.markdown(
        """
        <div class="status-warn">
            <span class="status-icon">&#x1F4CB;</span>
            <div class="status-body">
                <b>Belum ada rekomendasi</b>
                Buat rekomendasi terlebih dahulu dari halaman Recommendation.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("views/recommendation.py", label="&#x1F957;  Buka Recommendation", icon="🥗")
    st.stop()

budget = result["budget"]
totals = result["totals"]
remaining = budget.get("remaining_budget_idr")

# ── Metric Cards ──────────────────────────────────────────────────────────────
metric_cols = st.columns(4)
with metric_cols[0]:
    metric_card(
        "Anggaran Harian",
        format_rupiah(budget["daily_budget_idr"]) if budget["daily_budget_idr"] else "Tidak diatur",
        budget["city"],
        icon="&#x1F3E6;",
    )
with metric_cols[1]:
    status_display = budget["status"].replace("_", " ").title()
    metric_card("Estimasi Biaya", format_rupiah(totals["price_idr"]), status_display, icon="&#x1F4B8;")
with metric_cols[2]:
    remaining_note = "Sisa budget" if (remaining or 0) >= 0 else "Melebihi anggaran"
    metric_card("Sisa Anggaran", format_rupiah(remaining), remaining_note, icon="&#x1F4CA;")
with metric_cols[3]:
    cache_count = price_cache.summary()["total_records"]
    metric_card("Cache Harga", str(cache_count), "entri cache bulanan", icon="&#x1F5C4;&#xFE0F;")

st.markdown("<br>", unsafe_allow_html=True)

# ── Budget Progress Bar ────────────────────────────────────────────────────────
if budget["daily_budget_idr"] > 0:
    ratio = min(float(totals["price_idr"]) / float(budget["daily_budget_idr"]), 1.0)
    pct = ratio * 100
    bar_class = "ok" if budget["status"] == "within_budget" else "over"
    st.markdown(
        f"""
        <div style="margin-bottom:.4rem;">
            <span style="font-size:.84rem; font-weight:600; color:var(--ink-soft);">Penggunaan Budget</span>
            <span class="budget-pct {bar_class}" style="float:right;">{pct:.1f}%</span>
        </div>
        <div class="budget-bar-wrap">
            <div class="budget-bar-fill {bar_class}" style="width:{pct:.1f}%;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if budget["status"] == "within_budget":
        st.markdown(
            f"""
            <div class="status-good" style="margin-top:.6rem;">
                <span class="status-icon">&#x2705;</span>
                <div class="status-body">
                    <b>Dalam Budget</b>
                    Meal plan berada dalam budget dengan sisa {format_rupiah(remaining)}.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="status-warn" style="margin-top:.6rem;">
                <span class="status-icon">&#x26A0;&#xFE0F;</span>
                <div class="status-body">
                    <b>Over Budget</b>
                    Meal plan melebihi budget sebesar {format_rupiah(abs(remaining or 0))}.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── Rincian Biaya per Waktu Makan — styled cards ────────────────────────────────────
st.markdown('<div class="divider-label">&#x1F4CA; Rincian Biaya per Waktu Makan</div>', unsafe_allow_html=True)

MEAL_ICONS = {"breakfast": "🌅", "lunch": "☀️", "dinner": "🌙", "snack": "🍎"}
meal_cols = st.columns(4)
for col, meal_name in zip(meal_cols, MEAL_ORDER):
    meal = result["meal_plan"]["daily_meal_plan"][meal_name]
    m_totals = meal["totals"]
    icon = MEAL_ICONS.get(meal_name, "🍽️")
    label = meal.get("label", meal_name.title())
    foods_str = " · ".join(item["food_name"] for item in meal["food_list"])
    with col:
        st.markdown(
            f"""
            <div class="panel-card" style="animation: fadeInUp .35s ease both;">
                <div style="font-size:1.8rem; margin-bottom:.35rem;">{icon}</div>
                <div style="font-weight:800; font-size:.92rem; color:var(--ink); margin-bottom:.5rem;">{label}</div>
                <div class="kv-table">
                    <div class="kv-row">
                        <span class="kv-key">Kalori</span>
                        <span class="kv-val">{m_totals['calories']:.0f} kkal</span>
                    </div>
                    <div class="kv-row">
                        <span class="kv-key">Protein</span>
                        <span class="kv-val">{m_totals['protein']:.1f} g</span>
                    </div>
                    <div class="kv-row">
                        <span class="kv-key">Biaya</span>
                        <span class="kv-val badge-ok">{format_rupiah(m_totals['price_idr'])}</span>
                    </div>
                </div>
                <div style="color:var(--muted); font-size:.75rem; margin-top:.6rem; line-height:1.5;">{foods_str}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── Detail Harga Item ─────────────────────────────────────────────────────────
st.markdown('<div class="divider-label">&#x1F9FE; Detail Harga Item</div>', unsafe_allow_html=True)
item_rows = []
for meal_name in MEAL_ORDER:
    for item in result["meal_plan"]["daily_meal_plan"][meal_name]["food_list"]:
        item_rows.append(
            {
                "Waktu Makan": meal.get("label", meal_name.title()) if (meal := result["meal_plan"]["daily_meal_plan"][meal_name]) else meal_name.title(),
                "Makanan": item["food_name"],
                "Porsi": item["portion"],
                "Harga (Rp)": int(item["estimated_price_idr"]),
                "Sumber": _fmt_source(item.get("price_source", "unknown")),
                "Keyakinan": _fmt_confidence(item.get("price_confidence", "unknown")),
            }
        )

if item_rows:
    item_df = pd.DataFrame(item_rows)
    st.dataframe(
        item_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Harga (Rp)": st.column_config.NumberColumn(
                "Harga",
                format="Rp %d",
                help="Estimasi harga per porsi di kota terpilih",
            ),
            "Porsi": st.column_config.TextColumn("Porsi", width="small"),
            "Sumber": st.column_config.TextColumn("Sumber Harga"),
            "Keyakinan": st.column_config.TextColumn("Keyakinan"),
        },
    )

st.markdown("<br>", unsafe_allow_html=True)

# ── Recent Recommendations ─────────────────────────────────────────────────────
st.markdown('<div class="divider-label">&#x1F552; Riwayat Rekomendasi Terbaru</div>', unsafe_allow_html=True)
recent = store.list_recent(limit=10)
if recent:
    # Format raw data into human-readable display
    display_rows = []
    for row in recent:
        rem_idr = None
        # total_price_idr comes from the DB; we don't have budget here but can show cost
        display_rows.append({
            "ID": row["recommendation_id"][:8].upper(),
            "Waktu": _fmt_ts(row["generated_at"]),
            "Kota": row["city"],
            "Tujuan": _fmt_goal(row["goal"]),
            "Total Kalori": round(row["total_calories"], 0),
            "Total Protein": round(row["total_protein"], 1),
            "Total Biaya (Rp)": int(row["total_price_idr"]),
        })
    recent_df = pd.DataFrame(display_rows)
    st.dataframe(
        recent_df,
        width="stretch",
        hide_index=True,
        column_config={
            "ID": st.column_config.TextColumn(
                "ID Rekomendasi",
                help="8 karakter pertama dari ID unik rekomendasi",
                width="small",
            ),
            "Waktu": st.column_config.TextColumn("Dibuat Pada", width="medium"),
            "Kota": st.column_config.TextColumn("Kota", width="small"),
            "Tujuan": st.column_config.TextColumn("Tujuan Diet"),
            "Total Kalori": st.column_config.NumberColumn(
                "Kalori", format="%.0f kkal"
            ),
            "Total Protein": st.column_config.NumberColumn(
                "Protein", format="%.1f g"
            ),
            "Total Biaya (Rp)": st.column_config.NumberColumn(
                "Total Biaya", format="Rp %d"
            ),
        },
    )
else:
    st.markdown(
        """
        <div class="status-warn">
            <span class="status-icon">&#x1F4ED;</span>
            <div class="status-body">
                <b>Belum ada riwayat</b>
                Buat rekomendasi pertama Anda dari halaman Recommendation.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)
with st.expander("&#x1F4DD;  Catatan estimasi harga"):
    st.markdown(
        """
        Harga merupakan estimasi pasar, bukan harga transaksi langsung.
        Nilai disimpan berdasarkan makanan, kota, dan bulan agar penggunaan API lebih hemat.
        Jika Gemini tidak tersedia, aplikasi memakai fallback heuristik dan menandai sumber harga pada tabel.
        """
    )
