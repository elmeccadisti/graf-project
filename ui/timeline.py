import plotly.graph_objects as go
import streamlit as st

from core.models import ScheduleResult
from ui.helpers import menit_ke_hhmm

WARNA_DITERIMA = "#34B77F"   # hijau
WARNA_DITOLAK = "#F0647E"    # merah muda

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

    # Urutan baris di sumbu Y
    if mode_ruangan:
        nomor = sorted({result.rooms[a.name] for a, _ in semua if a.name in result.rooms})
        urutan_baris = [f"Ruang {n}" for n in nomor]
        if any(a.name not in result.rooms for a, _ in semua):
            urutan_baris.append("Ditolak")
    else:
        urutan_baris = [a.name for a, _ in semua]

    fig = go.Figure()
    for diterima, nama_status, warna in [
        (True, "Diterima", WARNA_DITERIMA),
        (False, "Ditolak", WARNA_DITOLAK),
    ]:
        items = [a for a, ok in semua if ok == diterima]
        if not items:
            continue
        fig.add_trace(
            go.Bar(
                orientation="h",
                y=[label_baris(a) for a in items],
                x=[a.duration for a in items],
                base=[a.start for a in items],
                name=nama_status,
                marker=dict(color=warna, line=dict(color="white", width=1)),
                text=[a.name for a in items] if mode_ruangan else None,
                textposition="inside",
                insidetextanchor="middle",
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

    # Sumbu X: menit -> label HH:MM
    awal = min(a.start for a, _ in semua)
    akhir = max(a.end for a, _ in semua)
    langkah = 60 if (akhir - awal) > 480 else 30
    batas_kiri = (awal // langkah) * langkah
    batas_kanan = -(-akhir // langkah) * langkah   # pembulatan ke atas
    tick_menit = list(range(batas_kiri, batas_kanan + 1, langkah))

    fig.update_layout(
        barmode="overlay",
        height=max(260, 90 + 42 * len(urutan_baris)),
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(
            range=[batas_kiri, batas_kanan],
            tickvals=tick_menit,
            ticktext=[menit_ke_hhmm(m) for m in tick_menit],
            title="Waktu",
            showgrid=True,
        ),
        yaxis=dict(
            categoryorder="array",
            categoryarray=urutan_baris,
            autorange="reversed",   # kegiatan pertama di atas
            title="",
        ),
    )
    return fig


def render_timeline(result: ScheduleResult) -> None:
    """Dipanggil Anggota 2 dari app.py."""
    fig = buat_figur_timeline(result)
    if fig is None:
        st.info("Belum ada data. Klik **Load Contoh Data** untuk mencoba.")
        return
    st.plotly_chart(fig, use_container_width=True)