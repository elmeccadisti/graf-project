from datetime import date

import streamlit as st

from ui.academic_planner import _halaman_kelola, _salin_data
from ui.dashboard import GAYA, HARI, _maskot_banner, _maskot_kartu, kalender
from ui.greedy import halaman_greedy
from ui.jadwal_greedy import daftar_mahasiswa, jadwal_tampil, susun
from ui.penyimpanan import sinkronkan_data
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
# 2. STYLING GLOBAL (1 HALAMAN)
# ==================================================

inject_css()
st.markdown(GAYA, unsafe_allow_html=True)
st.markdown(
    """<style>
    .stApp .block-container { padding-top: 2.2rem; padding-bottom: 3rem; }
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
    /* Pill selector Akademik vs Non-Akademik */
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        gap: 0.6rem;
        background: #FFFFFF;
        padding: 0.35rem 0.55rem;
        border-radius: 999px;
        border: 1px solid #E4E0F0;
        box-shadow: 0 6px 16px rgba(111, 98, 246, 0.08);
        width: fit-content;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label {
        padding: 0.35rem 0.95rem;
        border-radius: 999px;
        margin: 0 !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) {
        background: #E8E0FF;
        font-weight: 700;
    }
    .brand-bar {
        font-size: 2rem;
        font-weight: 900;
        color: #5B4BD6;
        line-height: 1.25;
        letter-spacing: -0.02em;
        margin-bottom: 0.9rem;
    }
    </style>""",
    unsafe_allow_html=True,
)


def _ke_tambah_tugas():
    st.session_state["kategori_input"] = "Akademik"
    st.session_state["bagian_kelola"] = "Tugas & Deadline"


# ==================================================
# 3. HEADER BERSIH (TANPA MENU NAVIGASI ATAS)
# ==================================================

st.markdown('<div class="brand-bar">SCHEDULIFY</div>', unsafe_allow_html=True)

if not sinkronkan_data(_salin_data):
    st.stop()

data = _salin_data(st.session_state["academic_data"])
hari_ini = date.today()
nama_hari = HARI[hari_ini.weekday()]
selesai = sum(t.get("status") == "Selesai" for t in data["tugas"])


# ==================================================
# 4. PILIH KATEGORI SEBELUM MENGISI
# ==================================================

st.markdown("**Mau jadwalkan apa hari ini?**")
kategori = st.radio(
    "Pilih jenis penjadwalan",
    ["Akademik", "Non-Akademik (Penjadwalan Greedy)"],
    horizontal=True,
    key="kategori_input",
    label_visibility="collapsed",
)


# ==================================================
# 5. KONTEN SESUAI KATEGORI (1 HERO SAJA)
# ==================================================

if kategori == "Akademik":
    kiri, kanan = st.columns([1, 1])
    kiri.markdown(
        '<div class="hero"><div><div class="judul">DASHBOARD<br>AKADEMIK</div>'
        '<p>Ringkasan kuliah & tugasmu</p></div>'
        f'{_maskot_banner()}</div>',
        unsafe_allow_html=True,
    )

    kelas = susun(data)["kelas"]
    kartu = [
        (len({k["nama"].casefold() for k in kelas}), "Mata Kuliah", "#A8E6DA", "kotak"),
        (sum(k["hari"] is not None for k in kelas), "Jadwal Kuliah", "#FFC4D8", "lambai"),
        (len(data["tugas"]) - selesai, "Tugas Aktif", "#C3DAFF", "tawa"),
        (selesai, "Tugas Selesai", "#FFE393", "bintang"),
    ]
    kanan.markdown(
        '<div class="grid">'
        + "".join(
            f'<div class="kartu" style="background:{w}"><div><b>{n}</b>{label}</div>'
            f'{_maskot_kartu(jenis)}</div>'
            for n, label, w, jenis in kartu
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        _halaman_kelola(data)
else:
    halaman_greedy()


# ==================================================
# 6. KALENDER & RINGKASAN HARI INI (SELALU TAMPIL)
# ==================================================

st.divider()
siapa = st.selectbox(
    "Jadwal milik",
    ["Semua mahasiswa"] + daftar_mahasiswa(data),
    key="filter_dashboard",
)
mahasiswa = None if siapa == "Semua mahasiswa" else siapa

utama, samping = st.columns([2.1, 1])

with utama.container(border=True):
    kalender(data, mahasiswa)

with samping:
    with st.container(border=True):
        st.subheader(f"Jadwal Hari Ini · {nama_hari}")
        hari_itu = sorted(
            (j for j in jadwal_tampil(data, mahasiswa) if j.get("hari") == nama_hari),
            key=lambda x: x.get("mulai", ""),
        )
        if not hari_itu:
            st.markdown(
                '<div class="kosong-hari">Kosong hari ini ✨</div>',
                unsafe_allow_html=True,
            )
        for j in hari_itu:
            if j["ditolak"]:
                st.caption("❌ Ditolak:")
            st.write(
                f"**{j.get('mulai')}-{j.get('selesai')}** "
                f"{j.get('mata_kuliah')} ({j.get('ruang') or '-'})"
            )

    with st.container(border=True):
        st.subheader("Deadline Terdekat")
        dekat = sorted(
            (
                t
                for t in data["tugas"]
                if t.get("status") != "Selesai"
                and t.get("tenggat", "") >= hari_ini.isoformat()
            ),
            key=lambda t: t["tenggat"],
        )[:5]
        if not dekat:
            st.write("Tidak ada deadline yang akan datang.")
        for t in dekat:
            st.write(f"**{t.get('nama')}** · {t['tenggat']}")
        st.button(
            "＋ Tambah Tugas",
            type="primary",
            on_click=_ke_tambah_tugas,
            use_container_width=True,
        )


# ==================================================
# 7. FOOTER
# ==================================================

st.divider()
st.caption("Schedulify | Proyek Matematika Diskrit")
