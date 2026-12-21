import plotly.graph_objects as go
import streamlit as st

from core.models import ScheduleResult
from ui.helpers import menit_ke_hhmm

WARNA_DITERIMA = "#5CD6C0"       # aqua mint Habitz
WARNA_DITERIMA_TEKS = "#124E44"
WARNA_DITOLAK = "#FFA6C1"        # bubblegum pink Habitz
WARNA_DITOLAK_TEKS = "#6E1D39"


def buat_figur_timeline(result: ScheduleResult) -> go.Figure | None:
    """Membuat Gantt chart dari ScheduleResult. Mengembalikan None jika data kosong."""
    semua = [(a, True) for a in result.accepted] + [(a, False) for a in result.rejected]
    if not semua:
        return None
    semua.sort(key=lambda p: (p[0].start, p[0].end, p[0].name))

    mode_ruangan = bool(result.rooms)

    def label_baris(a) -> str:
        if mode_ruangan:
            if a.name in result.rooms:
                return f"Ruang {result.rooms[a.name]}"
            return "Ditolak"
        return a.name

    if mode_ruangan:
        nomor = sorted({result.rooms[a.name] for a, _ in semua if a.name in result.rooms})
        urutan_baris = [f"Ruang {n}" for n in nomor]
        if any(a.name not in result.rooms for a, _ in semua):
            urutan_baris.append("Ditolak")
    else:
        urutan_baris = [a.name for a, _ in semua]

    fig = go.Figure()
    for diterima, nama_status, warna, warna_teks, border in [
        (True, "Diterima", WARNA_DITERIMA, WARNA_DITERIMA_TEKS, "#38BEA7"),
        (False, "Ditolak", WARNA_DITOLAK, WARNA_DITOLAK_TEKS, "#F285A8"),
    ]:
        items = [a for a, ok in semua if ok == diterima]
        if not items:
            continue

        if mode_ruangan:
            label_bar = [f"{a.name} ({menit_ke_hhmm(a.start)}–{menit_ke_hhmm(a.end)})" for a in items]
        else:
            label_bar = [f"{menit_ke_hhmm(a.start)} – {menit_ke_hhmm(a.end)}" for a in items]

        fig.add_trace(
            go.Bar(
                orientation="h",
                y=[label_baris(a) for a in items],
                x=[a.duration for a in items],
                base=[a.start for a in items],
                name=nama_status,
                width=0.62,
                marker=dict(color=warna, line=dict(color=border, width=1.2)),
                text=label_bar,
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color=warna_teks, size=11, family="Nunito, sans-serif"),
                customdata=[
                    [a.name, menit_ke_hhmm(a.start), menit_ke_hhmm(a.end), a.duration]
                    for a in items
                ],
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "%{customdata[1]} – %{customdata[2]}<br>"
                    "Durasi: %{customdata[3]} menit"
                    f"<extra>{nama_status}</extra>"
                ),
            )
        )

    # Membulatkan ujung batang (aman untuk Plotly versi lama)
    try:
        fig.update_traces(marker_cornerradius=10)
    except Exception:
        pass

    awal = min(a.start for a, _ in semua)
    akhir = max(a.end for a, _ in semua)
    langkah = 60 if (akhir - awal) > 480 else 30
    batas_kiri = (awal // langkah) * langkah
    batas_kanan = -(-akhir // langkah) * langkah
    tick_menit = list(range(batas_kiri, batas_kanan + 1, langkah))

    fig.update_layout(
        barmode="overlay",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Nunito, sans-serif", color="#1E1B2E"),
        height=max(280, 95 + 46 * len(urutan_baris)),
        margin=dict(l=8, r=12, t=34, b=16),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            bgcolor="rgba(255,255,255,0.65)",
        ),
        xaxis=dict(
            range=[batas_kiri, batas_kanan],
            tickvals=tick_menit,
            ticktext=[menit_ke_hhmm(m) for m in tick_menit],
            title="Waktu",
            showgrid=True,
            gridcolor="rgba(111, 98, 246, 0.10)",
            zeroline=False,
        ),
        yaxis=dict(
            categoryorder="array",
            categoryarray=urutan_baris,
            autorange="reversed",
            title="",
            showgrid=False,
        ),
    )
    return fig


def render_timeline(result: ScheduleResult) -> None:
    """Dipanggil dari app.py."""
    fig = buat_figur_timeline(result)
    if fig is None:
        st.info("Belum ada data. Klik **Load Contoh Data** untuk mencoba.")
        return
    st.plotly_chart(fig, use_container_width=True)
