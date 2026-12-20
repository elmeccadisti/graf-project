import streamlit as st

CSS = """
<style>
/* Kartu metrik: ungu muda, sudut bulat */
[data-testid="stMetric"] {
    background: #F4F0FB;
    border: 1px solid #E4D9F5;
    border-radius: 18px;
    padding: 14px 18px;
}
[data-testid="stMetricLabel"] { color: #6B4FA0; }

/* Tab */
button[data-baseweb="tab"] { font-weight: 600; }

/* Kotak alasan langkah (success/error) lebih bulat */
[data-testid="stAlert"] { border-radius: 14px; }

/* Header ungu */
.hero {
    background: linear-gradient(135deg, #A175E0 0%, #7B3FC4 100%);
    color: white;
    border-radius: 22px;
    padding: 24px 28px;
    margin-bottom: 18px;
}
.hero h1 { color: white; margin: 0; font-size: 1.9rem; padding: 0; }
.hero p  { color: #EBDDFB; margin: 6px 0 0 0; font-size: 1rem; }
</style>
"""


def konfigurasi_halaman() -> None:
    """Harus jadi perintah Streamlit PERTAMA di app.py."""
    st.set_page_config(
        page_title="Dashboard Penjadwalan",
        page_icon="📅",
        layout="wide",
    )


def terapkan_tema() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>Dashboard Penjadwalan Kegiatan</h1>
            <p>Greedy Earliest Finish Time dan algoritma pembanding</p>
        </div>
        """,
        unsafe_allow_html=True,
    )