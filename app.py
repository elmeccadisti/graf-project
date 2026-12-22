
from datetime import date

import streamlit as st

from ui.academic_planner import (
    _salin_data,
    render_academic_planner,
)

from ui.activity_manager import (
    render_activity_manager,
    render_dashboard,
)

from ui.dashboard import GAYA
from ui.penyimpanan import sinkronkan_data
from ui.styling import inject_css


# ============================================================
# 1. KONFIGURASI HALAMAN
# ============================================================

st.set_page_config(
    page_title="Schedulify - Dashboard Penjadwalan",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# 2. INJECT CSS
# ============================================================

inject_css()

st.markdown(
    GAYA,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <style>
    .stApp .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1500px;
    }

    .brand-bar {
        font-size: 2rem;
        font-weight: 900;
        color: #5B4BD6;
        letter-spacing: -0.02em;
        margin-bottom: 1rem;
    }

    .panel-title {
        font-size: 1.15rem;
        font-weight: 800;
        color: #332B50;
        margin-bottom: .2rem;
    }

    .panel-caption {
        color: #817B91;
        font-size: .85rem;
        margin-bottom: 1rem;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid #E9E4F4;
        border-radius: 16px;
        box-shadow: 0 4px 16px rgba(75, 58, 130, .045);
        background: #FFFFFF;
    }

    .stApp button[kind="primary"] {
        background: linear-gradient(
            135deg,
            #6F62F6,
            #8B7BFF
        );
        border: none;
        border-radius: 12px;
    }

    .stApp button[kind="secondary"] {
        border: 1px solid #E4E0F0;
        border-radius: 12px;
    }

    div[data-testid="stFormSubmitButton"] button {
        border-radius: 12px;
    }

    .tag-chip {
        display: inline-block;
        padding: 4px 10px;
        margin: 2px 3px 2px 0;
        border-radius: 20px;
        background: #F0EDFF;
        color: #6253C7;
        font-size: .75rem;
        font-weight: 700;
    }

    .event-item {
        padding: 9px 11px;
        border-radius: 10px;
        background: #F8F7FC;
        margin: 5px 0;
        border-left: 3px solid #8B7BFF;
    }

    @media (max-width: 800px) {
        .stApp .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. HEADER
# ============================================================

st.markdown(
    '<div class="brand-bar">SCHEDULIFY</div>',
    unsafe_allow_html=True,
)


# ============================================================
# 4. SINKRONISASI DATA
# ============================================================

if not sinkronkan_data(_salin_data):
    st.stop()


# Mengambil data akademik dari session state.
data = _salin_data(
    st.session_state["academic_data"]
)


# Tanggal hari ini.
hari_ini = date.today()


# ============================================================
# 5. LAYOUT DASHBOARD
# ============================================================

kiri, kanan = st.columns(
    [2.05, 1],
    gap="large",
)


# ============================================================
# 6. KOLOM KIRI
# ============================================================

with kiri:

    # Dashboard utama.
    render_dashboard(data)

    st.divider()

    # Pengelolaan mata kuliah dan jadwal.
    with st.expander(
        "🎓 Pengelolaan Mata Kuliah dan Jadwal Kuliah",
        expanded=False,
    ):

        st.caption(
            "Tambahkan mata kuliah, impor CSV, edit data, "
            "dan susun jadwal kuliah."
        )

        render_academic_planner(data)


# ============================================================
# 7. KOLOM KANAN
# ============================================================

with kanan:

    render_activity_manager(data)


# ============================================================
# 8. FOOTER
# ============================================================

st.divider()

st.caption(
    "Schedulify | Proyek Matematika Diskrit"
)
