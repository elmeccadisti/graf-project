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

    /* Jarak antara Hero Banner dan 4 kartu KPI */
    .hero {
        margin-bottom: 18px !important;
        box-sizing: border-box !important;
    }

    .grid, .kpi-grid {
        margin-top: 8px !important;
        margin-bottom: 18px !important;
        gap: 12px !important;
    }

    .kartu {
        box-sizing: border-box !important;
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

    /* Tombol AKTIF (primary), Simpan Form, dan Download */
    .stApp button[kind="primary"],
    .stApp button[data-testid="stBaseButton-primary"],
    .stApp div[data-testid="stFormSubmitButton"] button,
    .stApp .stDownloadButton > button {
        background: linear-gradient(135deg, #6F62F6, #8B7BFF) !important;
        border: 1.5px solid #6F62F6 !important;
        border-radius: 12px !important;
        color: #FFFFFF !important;
        box-shadow: 0 5px 14px rgba(111, 98, 246, 0.25) !important;
        transition: all 0.18s ease !important;
    }

    .stApp button[kind="primary"] p,
    .stApp button[data-testid="stBaseButton-primary"] p,
    .stApp div[data-testid="stFormSubmitButton"] button p,
    .stApp .stDownloadButton > button p {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }

    /* Tombol NON-AKTIF (secondary) */
    .stApp button[kind="secondary"],
    .stApp button[data-testid="stBaseButton-secondary"] {
        background: #FFFFFF !important;
        border: 1.5px solid #D6CEFF !important;
        border-radius: 12px !important;
        color: #5848C7 !important;
        box-shadow: none !important;
        transition: all 0.18s ease !important;
    }

    .stApp button[kind="secondary"] p,
    .stApp button[data-testid="stBaseButton-secondary"] p {
        color: #5848C7 !important;
        font-weight: 700 !important;
    }

    .stApp button[kind="secondary"]:hover,
    .stApp button[data-testid="stBaseButton-secondary"]:hover {
        background: #F4F1FF !important;
        border-color: #6F62F6 !important;
    }

    /* Garis pemisah lebih lembut */
    hr {
        border-color: #ECE7F8 !important;
        margin: 14px 0 !important;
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
