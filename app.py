
import streamlit as st
import pandas as pd

from core.algorithms import (
    greedy_earliest_finish,
    greedy_earliest_start,
    greedy_shortest_duration,
    interval_partitioning,
    welsh_powell_coloring,
)

from ui.input_panel import render_input_panel
from ui.timeline import render_timeline
from ui.explanation_panel import render_explanation
from ui.stats_panel import render_stats
from ui.styling import inject_css, render_hero_banner


# ==================================================
# 1. KONFIGURASI HALAMAN
# Harus menjadi perintah Streamlit pertama.
# ==================================================

st.set_page_config(
    page_title="Schedulify - Dashboard Penjadwalan",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# 2. STYLING DAN HEADER
# ==================================================

inject_css()

render_hero_banner(
    title="Dashboard Penjadwalan Kegiatan",
    subtitle="Greedy Algorithm dan Teori Graf",
)

st.caption(
    "Schedulify — Dashboard Penjadwalan Kegiatan "
    "menggunakan Algoritma Greedy dan Teori Graf."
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
# 4. INPUT KEGIATAN
# ==================================================

aktivitas, pilihan_algoritma = render_input_panel()


# ==================================================
# 5. PROSES PENJADWALAN
# ==================================================

if not aktivitas:
    st.divider()

    st.info(
        "Belum ada kegiatan untuk dijadwalkan. "
        "Tambahkan kegiatan melalui sidebar atau klik Load Contoh."
    )

else:
    try:
        if pilihan_algoritma not in ALGORITMA:
            st.error("Algoritma yang dipilih tidak tersedia.")

        else:
            hasil = ALGORITMA[pilihan_algoritma](aktivitas)

            st.divider()

            tab_dashboard, tab_perbandingan = st.tabs(
                ["Dashboard", "Perbandingan Algoritma"]
            )

            # ======================================
            # TAB 1: DASHBOARD UTAMA
            # ======================================

            with tab_dashboard:
                st.subheader("Hasil Penjadwalan")

                st.write(f"**Algoritma:** {hasil.algorithm}")

                # Statistik
                st.markdown("### Ringkasan Statistik")
                render_stats(hasil)

                st.divider()

                # Timeline
                st.markdown("### Visualisasi Jadwal")
                render_timeline(hasil)

                st.divider()

                # Penjelasan algoritma
                st.markdown("### Penjelasan Langkah Algoritma")
                render_explanation(hasil)

                # Pembagian ruangan
                if hasil.rooms:
                    st.divider()
                    st.markdown("### Pembagian Ruangan")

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
                        "Kegiatan Diterima": len(
                            hasil_algoritma.accepted
                        ),
                        "Kegiatan Ditolak": len(
                            hasil_algoritma.rejected
                        ),
                        "Jumlah Ruangan": jumlah_ruangan,
                    })

                df_perbandingan = pd.DataFrame(data_perbandingan)

                st.markdown("#### Tabel Perbandingan")

                st.dataframe(
                    df_perbandingan,
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown(
                    "#### Grafik Jumlah Kegiatan Diterima"
                )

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
        st.error(
            f"Terjadi kesalahan pada data kegiatan: {error}"
        )

    except Exception as error:
        st.error(
            f"Terjadi kesalahan saat menjalankan aplikasi: {error}"
        )
        st.exception(error)


# ==================================================
# 6. FOOTER
# ==================================================

st.divider()
st.caption("Schedulify | Proyek Matematika Diskrit")
