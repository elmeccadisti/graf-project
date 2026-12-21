import plotly.graph_objects as go
import streamlit as st

from core.models import ScheduleResult

WARNA_DONAT_DITERIMA = "#4CD3B8"
WARNA_DONAT_DITOLAK = "#FF7AA2"

ICON_DITERIMA = """
<svg viewBox="0 0 40 40" width="36" height="36" xmlns="http://www.w3.org/2000/svg">
  <rect x="7" y="7" width="26" height="26" rx="8" transform="rotate(45 20 20)" fill="#36C2A7"/>
  <circle cx="15" cy="18" r="2" fill="#183A37"/>
  <circle cx="25" cy="18" r="2" fill="#183A37"/>
  <circle cx="12" cy="22" r="2.6" fill="#FF8FB1" opacity="0.8"/>
  <circle cx="28" cy="22" r="2.6" fill="#FF8FB1" opacity="0.8"/>
  <path d="M16 23 Q20 28 24 23" stroke="#183A37" stroke-width="2" stroke-linecap="round" fill="none"/>
</svg>
"""

ICON_DITOLAK = """
<svg viewBox="0 0 40 40" width="36" height="36" xmlns="http://www.w3.org/2000/svg">
  <path d="M20 5 L35 33 L5 33 Z" fill="#F26B93" stroke="#F26B93" stroke-width="5" stroke-linejoin="round"/>
  <circle cx="16" cy="21" r="2" fill="#3B1D2A"/>
  <circle cx="24" cy="21" r="2" fill="#3B1D2A"/>
  <circle cx="12" cy="26" r="2.5" fill="#FFD1E0" opacity="0.9"/>
  <circle cx="28" cy="26" r="2.5" fill="#FFD1E0" opacity="0.9"/>
  <ellipse cx="20" cy="26.5" rx="3.2" ry="2.2" fill="#3B1D2A"/>
</svg>
"""

ICON_DURASI = """
<svg viewBox="0 0 40 40" width="36" height="36" xmlns="http://www.w3.org/2000/svg">
  <circle cx="20" cy="20" r="16" fill="#6D9CF8"/>
  <path d="M12 18 Q14.5 21 17 18" stroke="#1B2A4A" stroke-width="2" stroke-linecap="round" fill="none"/>
  <path d="M23 18 Q25.5 21 28 18" stroke="#1B2A4A" stroke-width="2" stroke-linecap="round" fill="none"/>
  <circle cx="11" cy="22" r="2.6" fill="#FF9FC0" opacity="0.85"/>
  <circle cx="29" cy="22" r="2.6" fill="#FF9FC0" opacity="0.85"/>
  <ellipse cx="20" cy="23.5" rx="3" ry="1.8" fill="#1B2A4A"/>
</svg>
"""

ICON_UTILISASI = """
<svg viewBox="0 0 40 40" width="36" height="36" xmlns="http://www.w3.org/2000/svg">
  <path d="M20 4 L24.5 13.5 L35 14.5 L27 21.8 L29.2 32 L20 26.8 L10.8 32 L13 21.8 L5 14.5 L15.5 13.5 Z" fill="#F5C63C" stroke="#F5C63C" stroke-width="3" stroke-linejoin="round"/>
  <circle cx="16" cy="19" r="1.9" fill="#3B2F2F"/>
  <circle cx="24" cy="19" r="1.9" fill="#3B2F2F"/>
  <circle cx="12.5" cy="22.5" r="2.3" fill="#FF7AA2" opacity="0.8"/>
  <circle cx="27.5" cy="22.5" r="2.3" fill="#FF7AA2" opacity="0.8"/>
  <path d="M17 23 Q20 26 23 23" stroke="#3B2F2F" stroke-width="1.8" stroke-linecap="round" fill="none"/>
</svg>
"""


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


def render_stats(result: ScheduleResult, wide: bool = False) -> None:
    """Menampilkan 4 kartu KPI pastel & donat chart."""
    if not (result.accepted or result.rejected):
        st.info("Belum ada data. Klik **Load Contoh Data** untuk mencoba.")
        return

    s = hitung_statistik(result)
    total = s["diterima"] + s["ditolak"]
    grid_class = "kpi-grid kpi-grid-wide" if wide else "kpi-grid"

    st.markdown(
        f"""
        <div class="{grid_class}">
            <div class="kpi-card kpi-mint">
                <div class="kpi-icon">{ICON_DITERIMA}</div>
                <div>
                    <div class="kpi-label">Diterima</div>
                    <div class="kpi-value">{s['diterima']} Kegiatan</div>
                </div>
            </div>
            <div class="kpi-card kpi-pink">
                <div class="kpi-icon">{ICON_DITOLAK}</div>
                <div>
                    <div class="kpi-label">Ditolak</div>
                    <div class="kpi-value">{s['ditolak']} Kegiatan</div>
                </div>
            </div>
            <div class="kpi-card kpi-blue">
                <div class="kpi-icon">{ICON_DURASI}</div>
                <div>
                    <div class="kpi-label">Durasi Terpakai</div>
                    <div class="kpi-value">{format_durasi(s['durasi_terpakai'])}</div>
                </div>
            </div>
            <div class="kpi-card kpi-yellow">
                <div class="kpi-icon">{ICON_UTILISASI}</div>
                <div>
                    <div class="kpi-label">Utilisasi</div>
                    <div class="kpi-value">{s['utilisasi']:.1f}%</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if result.rooms:
        st.caption(
            f"Mode multi-ruangan: {s['jumlah_ruangan']} ruangan. "
            "Utilisasi = durasi terpakai / (rentang waktu × jumlah ruangan)."
        )
    else:
        st.caption("Utilisasi = durasi terpakai / rentang waktu dari kegiatan paling awal sampai paling akhir.")

    fig = go.Figure(
        go.Pie(
            labels=["Diterima", "Ditolak"],
            values=[s["diterima"], s["ditolak"]],
            hole=0.62,
            marker=dict(
                colors=[WARNA_DONAT_DITERIMA, WARNA_DONAT_DITOLAK],
                line=dict(color="#FFFFFF", width=3),
            ),
            sort=False,
            textinfo="value+percent",
            textfont=dict(family="Nunito, sans-serif", size=12, color="#1E1B2E"),
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=240,
        margin=dict(l=10, r=10, t=10, b=10),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5),
        annotations=[
            dict(
                text=f"<b>{total}</b><br><span style='font-size:11px;color:#6B6580'>Total</span>",
                x=0.5,
                y=0.5,
                font=dict(size=20, family="Nunito, sans-serif", color="#1E1B2E"),
                showarrow=False,
            )
        ],
    )
    st.plotly_chart(fig, use_container_width=True)


# Alias agar kompatibel jika dipanggil dari demo_app.py / ui_preview.py
render_stats_panel = render_stats
