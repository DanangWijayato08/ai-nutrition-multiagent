from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from services.gemini_service import GeminiService
from app.ui import feature_card

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
        <span class="eyebrow">&#x2728; Multi-Agent Diet &amp; Budgeting System</span>
        <h1>Maksimalkan Nutrisi Anda<br>dengan AI Presisi</h1>
        <p>Rekomendasi makanan personal yang menggabungkan perhitungan nutrisi Python,
        retrieval basis data makanan Indonesia, Gemini AI, dan estimasi budget harian
        dalam satu alur yang efisien dan hemat API.</p>
        <span class="hero-badge">&#x1F916; Powered by Google Gemini &nbsp;&bull;&nbsp; &#x1F9EA; RAG + ChromaDB &nbsp;&bull;&nbsp; &#x1F4CA; Pure Python Nutrition Engine</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Feature Cards ─────────────────────────────────────────────────────────────
cols = st.columns(3, gap="large")
with cols[0]:
    feature_card(
        "🥗",
        "Rekomendasi Personal",
        "Target kalori, protein, dan menu dihitung dari profil serta tujuan diet Anda secara deterministik — tanpa halusinasi numerik.",
    )
with cols[1]:
    feature_card(
        "👛",
        "Estimasi Biaya Cerdas",
        "Harga diestimasi secara batch lalu disimpan dalam cache bulanan per kota. API Gemini gratis tidak boros untuk pertanyaan berulang.",
    )
with cols[2]:
    feature_card(
        "🤖",
        "Multi-Agent Efisien",
        "Gemini hanya menangani meal selection & estimasi harga. Validasi, kalkulasi, dan evaluasi dilakukan sepenuhnya oleh Python.",
    )

st.markdown("<br>", unsafe_allow_html=True)

# ── How it works ──────────────────────────────────────────────────────────────
st.markdown('<div class="divider-label">Cara Kerja</div>', unsafe_allow_html=True)

steps = [
    ("1", "Isi Profil", "Masukkan usia, tinggi, berat, aktivitas, dan tujuan diet Anda."),
    ("2", "Hitung Nutrisi", "Python menghitung BMR, TDEE, target kalori & protein secara presisi."),
    ("3", "Retrieval Makanan", "RAG (ChromaDB + spreadsheet) mencari kandidat makanan terbaik."),
    ("4", "Gemini Meal Plan", "Satu request compact ke Gemini untuk memilih ID makanan & porsi."),
    ("5", "Estimasi Harga", "Cache → Gemini batch → heuristik untuk estimasi biaya per kota."),
    ("6", "Evaluasi & Simpan", "Python memvalidasi hasil, lalu menyimpan ke SQLite untuk digunakan kembali."),
]

step_cols = st.columns(3, gap="medium")
for i, (num, title, desc) in enumerate(steps):
    with step_cols[i % 3]:
        st.markdown(
            f"""
            <div class="panel-card" style="margin-bottom:.8rem; animation: fadeInUp {0.1 + i*0.08:.2f}s ease both;">
                <div class="step-row">
                    <span class="step-badge">{num}</span>
                    <span style="font-weight:700; font-size:.9rem; color:var(--ink);">{title}</span>
                </div>
                <div style="color:var(--muted); font-size:.84rem; line-height:1.55; margin-top:.3rem;">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ── Navigation ────────────────────────────────────────────────────────────────
st.markdown('<div class="divider-label">Mulai Sekarang</div>', unsafe_allow_html=True)
menu_cols = st.columns(3, gap="large")
with menu_cols[0]:
    st.page_link("views/recommendation.py", label="🥗  Buat Rekomendasi", width='stretch')
with menu_cols[1]:
    st.page_link("views/chat.py", label="💬  Ngobrol dengan Asisten AI", width='stretch')
with menu_cols[2]:
    st.page_link("views/budget.py", label="💰  Lihat Anggaran", width='stretch')

st.markdown("<br>", unsafe_allow_html=True)

# ── Gemini Status ─────────────────────────────────────────────────────────────
service = GeminiService()
if service.is_available:
    st.markdown(
        f"""
        <div class="status-good">
            <span class="status-icon">&#x2705;</span>
            <div class="status-body">
                <b>Gemini siap digunakan</b>
                Model aktif: <code>{service.model}</code> &mdash; semua fitur AI tersedia.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div class="status-warn">
            <span class="status-icon">&#x26A0;&#xFE0F;</span>
            <div class="status-body">
                <b>GEMINI_API_KEY belum tersedia</b>
                Aplikasi tetap berjalan dengan fallback deterministik, tetapi respons AI
                dan estimasi harga akan menggunakan heuristik.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

with st.expander("&#x1F4A1;  Bagaimana aplikasi menghemat token Gemini?"):
    st.markdown(
        """
        - Form hanya diproses setelah tombol **Generate Recommendation** ditekan — tidak ada auto-call.
        - Gemini mengembalikan **ID makanan + multiplier porsi** saja, bukan JSON nutrisi panjang.
        - Kalori, protein, lemak, karbohidrat, dan evaluasi dihitung oleh **Python** (tanpa LLM).
        - Estimasi harga dilakukan **satu kali secara batch** dan disimpan per kota & periode bulan.
        - Chat hanya mengirim **konteks ringkas** dan maksimal **enam pesan terakhir**.
        """
    )
