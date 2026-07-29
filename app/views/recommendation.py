from __future__ import annotations

import json
import logging

import streamlit as st

from agents.supervisor_agent import SupervisorAgent
from app.ui import format_rupiah, metric_card, render_meals, kv_table, nutri_grid
from services.recommendation_store import RecommendationStore

logger = logging.getLogger(__name__)


@st.cache_resource
def load_supervisor() -> SupervisorAgent:
    return SupervisorAgent()


@st.cache_resource
def load_store() -> RecommendationStore:
    return RecommendationStore()


supervisor = load_supervisor()
store = load_store()

# ── Page Header ───────────────────────────────────────────────────────────────
st.title("Optimalkan Diet Anda dengan Rekomendasi Pintar")
st.markdown(
    '<div class="section-caption">Isi profil, tujuan, preferensi, dan budget. '
    'Gemini hanya dipanggil setelah tombol <b>Buat Rekomendasi</b> ditekan.</div>',
    unsafe_allow_html=True,
)

# ── Form ──────────────────────────────────────────────────────────────────────
with st.form("recommendation_form", clear_on_submit=False):

    profile_col, lifestyle_col = st.columns(2, gap="large")

    with profile_col:
        st.markdown(
            '<div class="step-row"><span class="step-badge">1</span>'
            '<span class="step-label">Profil Pengguna</span></div>',
            unsafe_allow_html=True,
        )
        gender_label = st.selectbox("Jenis kelamin", ["Laki-laki", "Perempuan"])
        age = st.number_input("Usia (tahun)", min_value=15, max_value=100, value=25, step=1)
        height = st.number_input("Tinggi badan (cm)", min_value=120.0, max_value=230.0, value=170.0, step=1.0)
        weight = st.number_input("Berat badan (kg)", min_value=30.0, max_value=300.0, value=65.0, step=0.5)

    with lifestyle_col:
        st.markdown(
            '<div class="step-row"><span class="step-badge">2</span>'
            '<span class="step-label">Gaya Hidup &amp; Tujuan</span></div>',
            unsafe_allow_html=True,
        )
        activity_label = st.selectbox(
            "Tingkat aktivitas",
            ["Sangat Jarang Olahraga", "Jarang Olahraga", "Cukup Olahraga", "Sering Olahraga", "Sangat Sering Olahraga"],
            index=2,
        )
        goal_label = st.selectbox(
            "Tujuan diet",
            ["Menurunkan Berat Badan", "Menjaga Berat Badan", "Menaikkan Berat Badan"],
            index=1,
        )
        daily_budget = st.number_input(
            "Budget makan per hari (Rp)",
            min_value=0,
            max_value=2_000_000,
            value=60_000,
            step=5_000,
            help="Isi 0 jika tidak ingin menggunakan batas budget.",
        )
        city = st.text_input("Kota estimasi harga", value="Surabaya")

    st.markdown(
        '<div class="step-row" style="margin-top:.8rem;"><span class="step-badge">3</span>'
        '<span class="step-label">Preferensi &amp; Pantangan</span></div>',
        unsafe_allow_html=True,
    )
    preference_col, exclusion_col = st.columns(2, gap="large")
    with preference_col:
        diet_label = st.selectbox("Preferensi pola makan", ["Tanpa batasan", "Vegetarian"])
    with exclusion_col:
        allergies_text = st.text_input("Alergi makanan", placeholder="contoh: udang, susu")
        disliked_text = st.text_input("Makanan yang tidak disukai", placeholder="contoh: hati, pare")

    submitted = st.form_submit_button(
        "&#x1F680;  Buat Rekomendasi",
        type="primary",
        width='stretch',
    )

# ── Submit Logic (unchanged) ──────────────────────────────────────────────────
if submitted:
    gender = {"Laki-laki": "male", "Perempuan": "female"}[gender_label]
    activity = {
        "Sangat Jarang Olahraga": "sedentary",
        "Jarang Olahraga": "light",
        "Cukup Olahraga": "moderate",
        "Sering Olahraga": "very_active",
        "Sangat Sering Olahraga": "extra_active",
    }[activity_label]
    goal = {
        "Menurunkan Berat Badan": "weight_loss",
        "Menjaga Berat Badan": "weight_maintenance",
        "Menaikkan Berat Badan": "weight_gain",
    }[goal_label]
    diet_type = {"Tanpa batasan": "no_restriction", "Vegetarian": "vegetarian"}[diet_label]
    user_data = {
        "gender": gender,
        "age": int(age),
        "height": float(height),
        "weight": float(weight),
        "activity_level": activity,
        "goal": goal,
    }
    preferences = {
        "daily_budget_idr": int(daily_budget),
        "city": city,
        "diet_type": diet_type,
        "allergies": [item.strip() for item in allergies_text.split(",") if item.strip()],
        "disliked_foods": [item.strip() for item in disliked_text.split(",") if item.strip()],
    }

    try:
        with st.spinner("Menghitung nutrisi, mengambil kandidat makanan, dan menyusun rekomendasi..."):
            result = supervisor.get_recommendation(user_data=user_data, preferences=preferences)
        st.session_state["recommendation_result"] = result
        st.success("&#x2705;  Recommendation berhasil dibuat dan disimpan.")
    except Exception as exc:
        logger.exception("Recommendation workflow failed")
        st.error(
            "Rekomendasi belum dapat diproses. Periksa dataset, konfigurasi API, atau coba kembali beberapa saat lagi."
        )
        with st.expander("Detail teknis untuk debugging"):
            st.code(str(exc))

if "recommendation_result" not in st.session_state:
    latest = store.latest()
    if latest and st.button("&#x1F4CB;  Tampilkan rekomendasi terakhir yang tersimpan"):
        st.session_state["recommendation_result"] = latest
        st.rerun()

# ── Results ───────────────────────────────────────────────────────────────────
result = st.session_state.get("recommendation_result")
if result:
    st.divider()

    nutrition = result["nutrition_summary"]
    totals = result["totals"]
    budget = result["budget"]
    evaluation = result["evaluation"]
    meta = result.get("meta", {})

    # Alert if fallback was used
    meal_meta = meta.get("meal_generation", {})
    if meal_meta.get("generation_source") == "fallback_after_error":
        st.warning(
            "**Menggunakan Menu Cadangan (Offline Mode)**\n\n"
            "Terdapat kendala saat menghubungi server AI (kuota habis / model tidak valid). "
            "Sistem secara otomatis mengaktifkan mode *fallback* sehingga Anda tetap mendapatkan "
            "rekomendasi diet yang dihitung secara matematis sesuai target nutrisi Anda. "
            "Untuk menggunakan AI kembali, silakan buat rekomendasi baru (tombol **Buat Rekomendasi**).",
            icon="⚠️"
        )


    # Metric Cards
    st.markdown(
        '<div class="step-row" style="margin-bottom:.8rem;">'
        '<span class="step-badge">&#x2714;</span>'
        '<span class="step-label">Hasil Rekomendasi</span></div>',
        unsafe_allow_html=True,
    )
    metric_cols = st.columns(5)
    with metric_cols[0]:
        metric_card("Target Kalori", f"{nutrition['target_calories']:.0f} kkal",
                    f"TDEE {nutrition['tdee']:.0f} kkal", icon="&#x1F525;")
    with metric_cols[1]:
        diff = result["evaluation"]["calorie_difference"]
        diff_str = f"{diff:+.0f} kkal"
        metric_card("Kalori Makanan", f"{totals['calories']:.0f} kkal", diff_str, icon="&#x1F37D;&#xFE0F;")
    with metric_cols[2]:
        metric_card("Protein", f"{totals['protein']:.1f} g",
                    f"Target {nutrition['protein_target']:.1f} g", icon="&#x1F4AA;")
    with metric_cols[3]:
        metric_card("Biaya Harian", format_rupiah(totals["price_idr"]), budget["city"], icon="&#x1F4B0;")
    with metric_cols[4]:
        metric_card("Air & BMI", f"{nutrition['water_recommendation']:.2f} L",
                    f"BMI {nutrition['bmi']['value']:.1f} ({nutrition['bmi']['category']})", icon="&#x1F4A7;")

    st.markdown("<br>", unsafe_allow_html=True)

    # Evaluation badge
    if evaluation["status"] == "PASS":
        st.markdown(
            """
            <div class="status-good">
                <span class="status-icon">&#x2705;</span>
                <div class="status-body">
                    <b>Validasi BERHASIL</b>
                    Meal plan memenuhi semua pemeriksaan nutrisi, protein, dan budget.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        feedback_items = "".join(f"<li>{fb}</li>" for fb in evaluation["feedback"])
        st.markdown(
            f"""
            <div class="status-warn">
                <span class="status-icon">&#x26A0;&#xFE0F;</span>
                <div class="status-body">
                    <b>Perlu Perhatian</b>
                    <ul style="margin:.4rem 0 0; padding-left:1.2rem;">{feedback_items}</ul>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Meal Plan Tabs
    st.subheader("&#x1F4C5;  Rencana Makan Harian")
    st.caption("Semua kartu di bawah berasal dari hasil yang sudah tersimpan. Membuka tab tidak memanggil Gemini lagi.")
    render_meals(result["meal_plan"]["daily_meal_plan"])

    st.markdown("<br>", unsafe_allow_html=True)

    # Summary Columns
    summary_col, budget_col = st.columns(2, gap="large")
    with summary_col:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown('<div class="info-section-title">&#x1F4CA; Ringkasan Nutrisi</div>', unsafe_allow_html=True)
        nutri_grid([
            ("BMI", f"{nutrition['bmi']['value']:.2f} ({nutrition['bmi']['category']})"),
            ("BMR", f"{nutrition['bmr']:.0f} kkal/day"),
            ("TDEE", f"{nutrition['tdee']:.0f} kkal/day"),
            ("Target Protein", f"{nutrition['protein_target']:.1f} g/day"),
            ("Estimasi Lemak", f"{totals['fat']:.1f} g/day"),
            ("Estimasi Karbohidrat", f"{totals['carbohydrate']:.1f} g/day"),
        ])
        st.markdown("</div>", unsafe_allow_html=True)
    with budget_col:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown('<div class="info-section-title">&#x1F4B3; Ringkasan Anggaran</div>', unsafe_allow_html=True)
        remaining_idr = budget.get("remaining_budget_idr")
        status_val = budget["status"].replace("_", " ").title()
        kv_table(
            [
                ("Anggaran Harian", format_rupiah(budget["daily_budget_idr"]) if budget["daily_budget_idr"] else "Tidak diatur"),
                ("Estimasi Biaya", format_rupiah(budget["estimated_daily_cost_idr"])),
                ("Sisa", format_rupiah(remaining_idr)),
                ("Status", status_val),
                ("Harga Cache", str(budget["cache_hits"])),
                ("Estimasi Baru", str(budget["new_estimates"])),
            ],
            badges={"over budget": "badge-warn", "within budget": "badge-ok"},
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.download_button(
        "&#x2B07;&#xFE0F;  Unduh JSON Rekomendasi",
        data=json.dumps(result, ensure_ascii=False, indent=2),
        file_name=f"recommendation_{result['recommendation_id']}.json",
        mime="application/json",
        width='stretch',
    )

    with st.expander("&#x1F527;  Alur teknis dan metadata token"):
        st.markdown("**Alur Kerja Sistem (Workflow):**")
        workflow_str = meta.get("workflow", "")
        if workflow_str:
            steps = [s.strip() for s in workflow_str.split("->")]
            html_steps = []
            for step in steps:
                label = step.replace('_', ' ').title()
                html_steps.append(
                    f'<div style="background: var(--mint); color: white; padding: 6px 14px; '
                    f'border-radius: 20px; font-size: 0.85rem; font-weight: 600; '
                    f'display: inline-block; box-shadow: var(--shadow-sm);">{label}</div>'
                )
            
            arrow = '<span style="color: var(--mint); font-size: 1.2rem; margin: 0 6px;">→</span>'
            flow_html = f'<div style="display: flex; flex-wrap: wrap; align-items: center; ' \
                        f'background: var(--white); padding: 16px; border-radius: var(--radius-md); ' \
                        f'border: 1px solid var(--line); margin-top: 8px; margin-bottom: 16px;">' + arrow.join(html_steps) + '</div>'
            st.markdown(flow_html, unsafe_allow_html=True)
        else:
            st.info("Workflow info not available.")
        
        st.markdown(f"**Jumlah kandidat makanan yang diretrieve:** `{meta.get('retrieval_count', 0)}` items")
        
        meal_meta = meta.get("meal_generation", {})
        price_meta = meta.get("price_generation", {})
        
        def clean_error_msg(err: str) -> str:
            err = str(err)
            prefix = ""
            if "RESOURCE_EXHAUSTED" in err or "429" in err:
                prefix = "429 RESOURCE EXHAUSTED (Limit Harian / IP Rate Limit).\n\nDetail Asli: "
            
            if len(err) > 400:
                return prefix + err[:397] + "..."
            return prefix + err
        
        st.divider()
        st.markdown("#### 1. Pembuatan Meal Plan (AI)")
        if meal_meta.get("generation_source") == "fallback_after_error":
            st.error(f"**Gagal memanggil AI.** Sistem menggunakan algoritma fallback.\n\n**Pesan Error:**\n`{clean_error_msg(meal_meta.get('warning', 'Unknown Error'))}`")
        else:
            st.success(f"Berhasil menggunakan model: **{meal_meta.get('model', 'Unknown')}**")
            m1, m2, m3 = st.columns(3)
            m1.metric("Prompt Tokens", meal_meta.get("prompt_tokens", 0))
            m2.metric("Output Tokens", meal_meta.get("output_tokens", 0))
            m3.metric("Total Tokens", meal_meta.get("total_tokens", 0))

        st.divider()
        st.markdown("#### 2. Estimasi Harga")
        if price_meta.get("generation_source") == "cache_only":
            st.info("⚡ Seluruh harga diambil dari Cache Lokal (SQLite). Tidak ada pemanggilan AI baru.")
        elif price_meta.get("generation_source") == "fallback_after_error":
            st.error(f"**Gagal memanggil AI.** Sistem menggunakan heuristik harga statis.\n\n**Pesan Error:**\n`{clean_error_msg(price_meta.get('warning', 'Unknown Error'))}`")
        else:
            st.success(f"Harga baru diestimasi menggunakan model: **{price_meta.get('model', 'Unknown')}**")
            p1, p2, p3 = st.columns(3)
            p1.metric("Prompt Tokens", price_meta.get("prompt_tokens", 0))
            p2.metric("Output Tokens", price_meta.get("output_tokens", 0))
            p3.metric("Total Tokens", price_meta.get("total_tokens", 0))
