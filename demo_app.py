"""
Aplikasi demo mandiri untuk mencoba komponen UI Anggota 3.
Jalankan: streamlit run demo_app.py

File ini hanya untuk preview. Saat integrasi, Anggota 2 tetap menghubungkan
komponen-komponen ui/ ke app.py utama.
"""
from dataclasses import dataclass
import streamlit as st

from ui.timeline import render_timeline
from ui.explanation_panel import render_explanation_panel
from ui.stats_panel import render_stats_panel
from ui.comparison_panel import render_algorithm_comparison
from ui.styling import inject_css, render_hero_banner

@dataclass
class Activity:
    name: str
    start: int
    end: int
    weight: int = 1


@dataclass
class Step:
    activity: Activity
    decision: str
    reason: str


@dataclass
class ScheduleResult:
    algorithm: str
    accepted: list
    rejected: list
    steps: list
    rooms: dict | None = None


belajar = Activity("Belajar", 9 * 60, 10 * 60)
meeting = Activity("Meeting", 9 * 60 + 30, 11 * 60)
olahraga = Activity("Olahraga", 10 * 60, 11 * 60)
membaca = Activity("Membaca", 11 * 60, 12 * 60)
belanja = Activity("Belanja", 10 * 60 + 30, 12 * 60)

eft = ScheduleResult(
    algorithm="Greedy EFT",
    accepted=[belajar, olahraga, membaca],
    rejected=[meeting, belanja],
    steps=[
        Step(belajar, "accepted", "Kegiatan Belajar dipilih karena selesai paling awal dan belum ada kegiatan terpilih."),
        Step(meeting, "rejected", "Kegiatan Meeting ditolak karena mulai pukul 09:30, sebelum kegiatan Belajar selesai pukul 10:00."),
        Step(olahraga, "accepted", "Kegiatan Olahraga diterima karena mulai tepat saat Belajar selesai. Keduanya tidak bentrok."),
        Step(belanja, "rejected", "Kegiatan Belanja ditolak karena waktunya bertumpang tindih dengan Olahraga."),
        Step(membaca, "accepted", "Kegiatan Membaca diterima karena dimulai setelah Olahraga selesai."),
    ],
)

earliest_start = ScheduleResult(
    algorithm="Earliest Start First",
    accepted=[belajar, membaca],
    rejected=[meeting, olahraga, belanja],
    steps=[],
)
shortest_duration = ScheduleResult(
    algorithm="Shortest Duration First",
    accepted=[belajar, olahraga, membaca],
    rejected=[meeting, belanja],
    steps=[],
)

st.set_page_config(page_title="Schedulify — Dashboard Penjadwalan", page_icon="🗓️", layout="wide")
inject_css()
render_hero_banner(
    "Dashboard Penjadwalan Kegiatan",
    "Greedy Earliest Finish Time dan algoritma pembanding",
)

tab_dashboard, tab_comparison = st.tabs(["📅 Dashboard", "📊 Perbandingan Algoritma"])
with tab_dashboard:
    col_timeline, col_stats = st.columns([1.45, 1])

    with col_timeline:
        st.markdown('<div class="ui-card-title">Timeline</div>', unsafe_allow_html=True)
        render_timeline(eft)

    with col_stats:
        st.markdown('<div class="ui-card-title">Statistik</div>', unsafe_allow_html=True)
        render_stats_panel(eft, wide=False)

    st.markdown('<div class="ui-card-title">Alasan per langkah</div>', unsafe_allow_html=True)
    render_explanation_panel(eft)


with tab_comparison:
    render_algorithm_comparison({
        "Greedy EFT": eft,
        "Earliest Start First": earliest_start,
        "Shortest Duration First": shortest_duration,
    })
