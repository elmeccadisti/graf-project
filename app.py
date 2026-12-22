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
# 2. STYLING & TOP NAVBAR
# ==================================================

inject_css()
st.markdown(
    """<style>
    .stApp .block-container { padding-top: 4.2rem; }
    .stApp button[data-testid="stBaseButton-secondary"],
    .stApp button[kind="secondary"] {
        background: #FFFFFF !important;
        border: 1px solid #E4E0F0 !important;
        border-radius: 999px !important;
    }
    .stApp button[data-testid="stBaseButton-secondary"] p,
    .stApp button[kind="secondary"] p {
        color: #29233F !important;
        font-weight: 700 !important;
    }
    .stApp button[data-testid="stBaseButton-primary"],
    .stApp button[kind="primary"] {
        background: linear-gradient(135deg, #6F62F6 0%, #8B7BFF 100%) !important;
        border: none !important;
        border-radius: 999px !important;
    }
    .stApp button[data-testid="stBaseButton-primary"] p,
    .stApp button[kind="primary"] p {
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF !important;
        border-radius: 20px !important;
        border: 1px solid rgba(214, 198, 248, 0.65) !important;
        box-shadow: 0 8px 24px rgba(111, 98, 246, 0.07) !important;
    }
    </style>""",
    unsafe_allow_html=True,
)

MENU = [
    "Penjadwalan Greedy",
    "Dashboard Akademik",
    "Kelola Kuliah",
]


def _pindah(nama):
    st.session_state["halaman"] = nama


st.session_state.setdefault("halaman", "Penjadwalan Greedy")

merek, *tombol = st.columns([1.5, 1, 1, 0.9])
merek.markdown(
    '<div style="font-size:2rem;font-weight:900;color:#5B4BD6;'
    'line-height:1.3;letter-spacing:-0.02em;">SCHEDULIFY</div>',
    unsafe_allow_html=True,
)

for kolom, nama in zip(tombol, MENU):
    kolom.button(
        nama,
        key=f"nav_{nama}",
        type="primary" if st.session_state["halaman"] == nama else "secondary",
        on_click=_pindah,
        args=(nama,),
        use_container_width=True,
    )


# ==================================================
# 3. ROUTING HALAMAN
# ==================================================

if st.session_state["halaman"] != "Penjadwalan Greedy":
    render_academic_planner(st.session_state["halaman"])
else:
    halaman_greedy()


# ==================================================
# 4. FOOTER
# ==================================================

st.divider()
st.caption("Schedulify | Proyek Matematika Diskrit")
