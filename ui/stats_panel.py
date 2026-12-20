import plotly.graph_objects as go
import streamlit as st

from core.models import ScheduleResult
from ui.timeline import WARNA_DITERIMA, WARNA_DITOLAK


def format_durasi(menit: int) -> str:
    """210 -> '3 jam 30 menit'"""
    jam, sisa = divmod(menit, 60)
    if jam and sisa:
        return f"{jam} jam {sisa} menit"
    if jam:
        return f"{jam} jam"
    return f"{sisa} menit"


def hitung_statistik(result: ScheduleResult) -> dict:
    semua = result.accepted + result.rejected
    durasi_terpakai = sum(a.duration for a in result.accepted)

    rentang = 0
    if semua:
        rentang = max(a.end for a in semua) - min(a.start for a in semua)

    # Mode multi-ruangan: kapasitas = rentang waktu x jumlah ruangan
    jumlah_ruangan = len(set(result.rooms.values())) if result.rooms else 1
    kapasitas = rentang * jumlah_ruangan
    utilisasi = (durasi_terpakai / kapasitas * 100) if kapasitas else 0.0

    return {
        "diterima": len(result.accepted),
        "ditolak": len(result.rejected),
        "durasi_terpakai": durasi_terpakai,
        "utilisasi": utilisasi,
        "jumlah_ruangan": jumlah_ruangan,
    }


def render_stats(result: ScheduleResult) -> None:
    """Dipanggil Anggota 2 dari app.py."""
    if not (result.accepted or result.rejected):
        st.info("Belum ada data. Klik **Load Contoh Data** untuk mencoba.")
        return

    s = hitung_statistik(result)

    kolom = st.columns(4)
    kolom[0].metric("Diterima", s["diterima"])
    kolom[1].metric("Ditolak", s["ditolak"])
    kolom[2].metric("Durasi terpakai", format_durasi(s["durasi_terpakai"]))
    kolom[3].metric("Utilisasi", f"{s['utilisasi']:.1f}%")

    if result.rooms:
        st.caption(
            f"Mode multi-ruangan: {s['jumlah_ruangan']} ruangan. "
            "Utilisasi = durasi terpakai / (rentang waktu x jumlah ruangan)."
        )
    else:
        st.caption("Utilisasi = durasi terpakai / rentang waktu dari kegiatan paling awal sampai paling akhir.")

    fig = go.Figure(
        go.Pie(
            labels=["Diterima", "Ditolak"],
            values=[s["diterima"], s["ditolak"]],
            hole=0.55,
            marker=dict(colors=[WARNA_DITERIMA, WARNA_DITOLAK]),
            sort=False,
            textinfo="value+percent",
        )
    )
    fig.update_layout(
        height=280,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig, use_container_width=True)