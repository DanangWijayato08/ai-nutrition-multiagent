from pathlib import Path
import sys

# --- Patch for Streamlit Cloud sqlite3 ---
try:
    __import__("pysqlite3")
    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except ImportError:
    pass
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from app.ui import inject_styles

st.set_page_config(
    page_title="Precision AI Nutrition",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()

pages = [
    st.Page("views/home.py", title="Beranda", icon="🏠", default=True),
    st.Page("views/recommendation.py", title="Rekomendasi", icon="🥗"),
    st.Page("views/chat.py", title="Obrolan", icon="💬"),
    st.Page("views/budget.py", title="Anggaran", icon="💰"),
]

navigation = st.navigation(pages, position="sidebar")
navigation.run()
