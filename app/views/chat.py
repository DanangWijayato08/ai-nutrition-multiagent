from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from agents.customer_service_agent import CustomerServiceAgent
from services.recommendation_store import RecommendationStore


@st.cache_resource
def load_customer_service() -> CustomerServiceAgent:
    return CustomerServiceAgent()


@st.cache_resource
def load_store() -> RecommendationStore:
    return RecommendationStore()


agent = load_customer_service()
store = load_store()

# ── Page Header ───────────────────────────────────────────────────────────────
st.title("&#x1F4AC;  Ngobrol dengan Asisten Nutrisi AI")
st.markdown(
    '<div class="section-caption">'
    'Chat memakai konteks ringkas, maksimal enam pesan terakhir, dan rekomendasi aktif bila tersedia.'
    '</div>',
    unsafe_allow_html=True,
)

# ── Active Recommendation Context ─────────────────────────────────────────────
active_recommendation = st.session_state.get("recommendation_result") or store.latest()
if active_recommendation:
    rec_id = active_recommendation["recommendation_id"][:8]
    goal = active_recommendation["nutrition_summary"]["user"]["goal"].replace("_", " ").title()
    st.markdown(
        f"""
        <div class="status-good" style="margin-bottom:1rem;">
            <span class="status-icon">&#x1F4CB;</span>
            <div class="status-body">
                <b>Konteks Rekomendasi Aktif</b>
                ID: <code>{rec_id}</code> &nbsp;&bull;&nbsp; Goal: <b>{goal}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <div class="status-warn" style="margin-bottom:1rem;">
            <span class="status-icon">&#x26A0;&#xFE0F;</span>
            <div class="status-body">
                <b>Belum ada rekomendasi aktif</b>
                Chat tetap dapat menjawab pertanyaan nutrisi umum.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Quick Prompt Chips ────────────────────────────────────────────────────────
quick_prompts = [
    ("&#x1F914;", "Mengapa menu ini cocok untuk tujuan diet saya?"),
    ("&#x1F504;", "Bagaimana cara mengganti makanan yang tidak saya sukai?"),
    ("&#x1F4B8;", "Bagaimana menjaga budget makan tetap hemat?"),
]

st.markdown('<div style="display:flex; gap:.5rem; flex-wrap:wrap; margin-bottom:.75rem;">', unsafe_allow_html=True)
chip_cols = st.columns(3)
for col, (emoji, prompt_text) in zip(chip_cols, quick_prompts):
    with col:
        if st.button(f"{emoji}  {prompt_text}", width='stretch', key=f"chip_{prompt_text[:20]}"):
            st.session_state["pending_chat_prompt"] = prompt_text
st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="divider-label">Percakapan</div>', unsafe_allow_html=True)

# ── Chat State ────────────────────────────────────────────────────────────────
if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = [
        {
            "role": "assistant",
            "content": "Halo! Saya dapat membantu menjelaskan rekomendasi makanan, nutrisi, porsi, dan budget Anda. Ada yang ingin ditanyakan?",
        }
    ]

# ── Render Messages ───────────────────────────────────────────────────────────
for message in st.session_state["chat_messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ── Handle Input ──────────────────────────────────────────────────────────────
prompt = st.chat_input("Tulis pertanyaan Anda...")
if not prompt:
    prompt = st.session_state.pop("pending_chat_prompt", None)

if prompt:
    st.session_state["chat_messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history_for_api = st.session_state["chat_messages"][:-1]
    with st.chat_message("assistant"):
        with st.spinner("AI sedang menyusun jawaban..."):
            try:
                response = agent.get_response(
                    question=prompt,
                    history=history_for_api,
                    active_recommendation=active_recommendation,
                )
                answer = response["answer"]
                st.markdown(answer)
                with st.expander("&#x1F50D;  Pengetahuan makanan yang digunakan"):
                    if response["context"]:
                        for food in response["context"]:
                            st.write(
                                f"• **{food['name']}** — {food['calories']:.0f} kcal, "
                                f"{food['proteins']:.1f} g protein"
                            )
                    else:
                        st.write("Tidak ada konteks makanan spesifik yang digunakan.")
            except Exception as exc:
                answer = "Maaf, layanan chat sedang tidak tersedia. Silakan coba kembali setelah beberapa saat."
                st.error(answer)
                with st.expander("Detail teknis"):
                    st.code(str(exc))
    st.session_state["chat_messages"].append({"role": "assistant", "content": answer})

# ── Clear History ─────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
if st.button("&#x1F5D1;&#xFE0F;  Hapus riwayat chat", width='content'):
    st.session_state["chat_messages"] = st.session_state["chat_messages"][:1]
    st.rerun()
