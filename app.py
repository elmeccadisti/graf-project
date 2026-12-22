import streamlit as st

from ui.academic_planner import render_academic_planner
from ui.greedy import halaman_greedy
from ui.styling import inject_css


# ==================================================
# 1. KONFIGURASI HALAMAN
# ==================================================

st.set_page_config(
    page_title="Schedulify - Dashboard Penjadwalan",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ==================================================
# 2. STYLING DAN HEADER
# ==================================================

inject_css()
st.markdown("""<style>
.stApp .block-container { padding-top: 4.5rem; }
.stApp button[data-testid="stBaseButton-secondary"],
.stApp button[kind="secondary"] {
    background: #FFFFFF !important; border: 1px solid #E4E0F0 !important; }
.stApp button[data-testid="stBaseButton-secondary"] p,
.stApp button[kind="secondary"] p { color: #29233F !important; }
.stApp button[data-testid="stBaseButton-primary"] p,
.stApp button[kind="primary"] p,
.stApp button[data-testid="stBaseButton-primaryFormSubmit"] p,
.stApp button[kind="primaryFormSubmit"] p { color: #FFFFFF !important; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #FFFFFF; }
</style>""", unsafe_allow_html=True)

st.markdown(
    '<div style="font-size:2.1rem;font-weight:900;color:#5B4BD6;">SCHEDULIFY</div>',
    unsafe_allow_html=True,
)

jenis = st.radio(
    "Mau mengisi jadwal apa?",
    ["Akademik", "Non-Akademik"],
    horizontal=True,
    key="jenis_jadwal",
)

if jenis == "Akademik":
    render_academic_planner()
else:
    halaman_greedy()


# ==================================================
# 6. FOOTER
# ==================================================

st.divider()
st.caption("Schedulify | Proyek Matematika Diskrit")
