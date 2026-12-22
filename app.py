import streamlit as st
import pandas as pd

from core.algorithms import (
    greedy_earliest_finish,
    greedy_earliest_start,
    greedy_shortest_duration,
    interval_partitioning,
    welsh_powell_coloring,
)

from ui.academic_planner import render_academic_planner
from ui.input_panel import render_input_panel
from ui.timeline import render_timeline
from ui.explanation_panel import render_explanation
from ui.stats_panel import render_stats
from ui.styling import inject_css, render_hero_banner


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
.stApp button[kind="primary"] p { color: #FFFFFF !important; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #FFFFFF; }
</style>""", unsafe_allow_html=True)

MENU = [
    "Penjadwalan Greedy",
    "Dashboard Akademik",
    "Kelola Kuliah",
]


def _pindah(nama):
    st.session_state["halaman"] = nama


st.session_state.setdefault("halaman", "Dashboard Akademik")
merek, *tombol = st.columns([1.5, 1, 1, 0.8])
merek.markdown(
    '<div style="font-size:2.1rem;font-weight:900;color:#5B4BD6;'
    'line-height:1.3;">SCHEDULIFY</div>',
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

if st.session_state["halaman"] != "Penjadwalan Greedy":
    render_academic_planner(st.session_state["halaman"])
    st.stop()

render_hero_banner(
    title="Dashboard Penjadwalan Kegiatan",
    subtitle="Greedy Algorithm dan Teori Graf",
)


# ==================================================
# 3. DAFTAR ALGORITMA
# ==================================================

ALGORITMA = {
    "eft": greedy_earliest_finish,
    "est": greedy_earliest_start,
    "sdf": greedy_shortest_duration,
    "interval": interval_partitioning,
    "welsh_powell": welsh_powell_coloring,
}


# ==================================================
# 4. INPUT KEGIATAN (satu halaman utama)
# ==================================================

aktivitas, pilihan_algoritma = render_input_panel()


# ==================================================
# 5. PROSES PENJADWALAN
# ==================================================

if not aktivitas:
    st.info(
        "Belum ada kegiatan untuk dijadwalkan. "
        "Tambahkan kegiatan pada form di atas atau klik **Load Contoh**."
    )

else:
    try:
        if pilihan_algoritma not in ALGORITMA:
            st.error("Algoritma yang dipilih tidak tersedia.")

        else:
            hasil = ALGORITMA[pilihan_algoritma](aktivitas)

            tab_dashboard, tab_perbandingan = st.tabs(
                ["Dashboard", "Perbandingan Algoritma"]
            )

            # ======================================
            # TAB 1: DASHBOARD UTAMA
            # ======================================

            with tab_dashboard:
                st.caption(f"Algoritma aktif: **{hasil.algorithm}**")

                col_timeline, col_stats = st.columns([1.45, 1], gap="medium")

                with col_timeline:
                    st.markdown(
                        '<div class="ui-card-title">Timeline</div>',
                        unsafe_allow_html=True,
                    )
                    render_timeline(hasil)

                with col_stats:
                    st.markdown(
                        '<div class="ui-card-title">Statistik</div>',
                        unsafe_allow_html=True,
                    )
                    render_stats(hasil, wide=False)

                st.markdown(
                    '<div class="ui-card-title">Alasan per langkah</div>',
                    unsafe_allow_html=True,
                )
                render_explanation(hasil)

                # Pembagian ruangan
                if hasil.rooms:
                    st.markdown(
                        '<div class="ui-card-title" style="margin-top:1rem;">Pembagian Ruangan</div>',
                        unsafe_allow_html=True,
                    )
                    data_ruangan = pd.DataFrame([
                        {
                            "Nama Kegiatan": nama,
                            "Ruangan": f"Ruangan {nomor}",
                        }
                        for nama, nomor in hasil.rooms.items()
                    ])
                    st.dataframe(
                        data_ruangan,
                        use_container_width=True,
                        hide_index=True,
                    )

            # ======================================
            # TAB 2: PERBANDINGAN ALGORITMA
            # ======================================

            with tab_perbandingan:
                st.subheader("Perbandingan Algoritma")
                st.write(
                    "Bandingkan jumlah kegiatan yang berhasil "
                    "dijadwalkan oleh setiap algoritma."
                )

                hasil_perbandingan = {
                    "Greedy EFT": greedy_earliest_finish(aktivitas),
                    "Greedy EST": greedy_earliest_start(aktivitas),
                    "Greedy SDF": greedy_shortest_duration(aktivitas),
                    "Interval Partitioning": interval_partitioning(aktivitas),
                    "Welsh-Powell": welsh_powell_coloring(aktivitas),
                }

                data_perbandingan = []
                for nama, hasil_algoritma in hasil_perbandingan.items():
                    jumlah_ruangan = (
                        len(set(hasil_algoritma.rooms.values()))
                        if hasil_algoritma.rooms
                        else 1
                    )
                    data_perbandingan.append({
                        "Algoritma": nama,
                        "Kegiatan Diterima": len(hasil_algoritma.accepted),
                        "Kegiatan Ditolak": len(hasil_algoritma.rejected),
                        "Jumlah Ruangan": jumlah_ruangan,
                    })

                df_perbandingan = pd.DataFrame(data_perbandingan)

                st.markdown("#### Tabel Perbandingan")
                st.dataframe(
                    df_perbandingan,
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown("#### Grafik Jumlah Kegiatan Diterima")
                grafik = df_perbandingan.set_index("Algoritma")[
                    ["Kegiatan Diterima"]
                ]
                st.bar_chart(grafik)

                st.caption(
                    "Catatan: Interval Partitioning dan Welsh-Powell "
                    "merupakan algoritma multi-ruangan. Keduanya "
                    "mengalokasikan seluruh kegiatan ke ruangan "
                    "tanpa konflik, sehingga hasilnya tidak bisa "
                    "dibandingkan langsung dengan algoritma seleksi "
                    "satu ruangan hanya berdasarkan jumlah kegiatan "
                    "diterima."
                )

    except ValueError as error:
        st.error(f"Terjadi kesalahan pada data kegiatan: {error}")

    except Exception as error:
        st.error(f"Terjadi kesalahan saat menjalankan aplikasi: {error}")
        st.exception(error)


# ==================================================
# 6. FOOTER
# ==================================================

st.divider()
st.caption("Schedulify | Proyek Matematika Diskrit")
