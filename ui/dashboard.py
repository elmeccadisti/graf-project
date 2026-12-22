"""Dashboard Akademik: banner, kartu ringkasan, dan kalender."""
import calendar
from datetime import date
from html import escape

import streamlit as st

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

GAYA = """<style>
@import url('https://fonts.googleapis.com/css2?family=Lilita+One&display=swap');
.hero,.kartu{border-radius:16px;box-shadow:0 6px 16px #6c5ce722}
.hero{background:linear-gradient(120deg,#6C5CE7,#A29BFE);padding:34px 28px;
 min-height:232px;display:flex;justify-content:space-between;align-items:center}
.stApp .hero div,.stApp .hero p{color:#fff}
.hero .judul{font:44px/1.15 'Lilita One',sans-serif}
.hero svg{width:40%;max-width:200px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.kartu{padding:14px 20px;min-height:108px;color:#29405F}
.kartu b{display:block;font:40px 'Lilita One',sans-serif}
.kal{overflow-x:auto}
.kal table{width:100%;min-width:480px;table-layout:fixed;border-collapse:collapse;
 background:#fff;color:#29233F}
.kal th,.kal td{border:1px solid #E4E0F0;padding:5px;vertical-align:top}
.kal th{background:#F1EEFD;text-align:center}
.kal td{height:62px;font-size:.85rem;overflow-wrap:anywhere}
.kal .luar{color:#aaa;background:#F8F7FC}
.kal .kini{background:#FFF7D6}
.kal .kini>b{background:#8B7CF0;color:#fff;border-radius:50%;padding:1px 6px}
.chip{border-radius:5px;padding:1px 5px;margin-top:3px;font-size:.72rem}
.ungu{background:#EDE9FF}.pink{background:#FFE8F1}
.kosong-hari{background:#FFF4D9;color:#8A6410;border-radius:10px;padding:18px;
 text-align:center;margin-bottom:1rem}
</style>"""


def _wajah(x, y, warna):
    return (f'<circle cx="{x}" cy="{y}" r="30" fill="{warna}"/>'
            f'<circle cx="{x-10}" cy="{y-5}" r="3.5" fill="#29233F"/>'
            f'<circle cx="{x+10}" cy="{y-5}" r="3.5" fill="#29233F"/>'
            f'<path d="M{x-12} {y+7}q12 13 24 0" fill="none" stroke="#29233F" '
            'stroke-width="3" stroke-linecap="round"/>')


def _geser(langkah):
    tahun, bulan = st.session_state["bulan_tampil"]
    total = tahun * 12 + bulan - 1 + langkah
    st.session_state["bulan_tampil"] = (total // 12, total % 12 + 1)


def kalender(data):
    hari_ini = date.today()
    tahun, bulan = st.session_state.setdefault(
        "bulan_tampil", (hari_ini.year, hari_ini.month))

    judul, mundur, maju = st.columns([8, 1, 1])
    judul.subheader(f"Kalender · {BULAN[bulan - 1]} {tahun}")
    mundur.button("‹", on_click=_geser, args=(-1,), key="bulan_mundur")
    maju.button("›", on_click=_geser, args=(1,), key="bulan_maju")

    html = "".join(f"<th>{h[:3]}</th>" for h in HARI)
    html = f"<tr>{html}</tr>"

    for minggu in calendar.Calendar().monthdatescalendar(tahun, bulan):
        html += "<tr>"
        for tgl in minggu:
            if tgl.month != bulan:
                html += f'<td class="luar">{tgl.day}</td>'
                continue

            isi = f"<b>{tgl.day}</b>"
            for j in sorted(data["jadwal"], key=lambda x: x.get("mulai", "")):
                if j.get("hari") == HARI[tgl.weekday()]:
                    isi += (f'<div class="chip ungu">{escape(j.get("mulai", ""))} '
                            f'{escape(j.get("mata_kuliah", ""))}</div>')
            for t in data["tugas"]:
                if t.get("tenggat") == tgl.isoformat():
                    tanda = "✅" if t.get("status") == "Selesai" else "📝"
                    isi += (f'<div class="chip pink">{tanda} '
                            f'{escape(t.get("nama", "Tugas"))}</div>')

            kelas = ' class="kini"' if tgl == hari_ini else ""
            html += f"<td{kelas}>{isi}</td>"
        html += "</tr>"

    st.markdown(f'<div class="kal"><table>{html}</table></div>',
                unsafe_allow_html=True)


def _ke_tugas():
    st.session_state["halaman"] = "Kelola Kuliah"
    st.session_state["bagian_kelola"] = "Tugas & Deadline"


def dashboard(data):
    st.markdown(GAYA, unsafe_allow_html=True)
    hari_ini = date.today()
    nama_hari = HARI[hari_ini.weekday()]
    selesai = sum(t.get("status") == "Selesai" for t in data["tugas"])

    kiri, kanan = st.columns([1, 1])
    wajah = (_wajah(55, 45, "#8FE3CF") + _wajah(140, 80, "#FFB8D2")
             + _wajah(65, 130, "#FFDD6E"))
    kiri.markdown(
        '<div class="hero"><div><div class="judul">DASHBOARD<br>AKADEMIK</div>'
        '<p>Ringkasan kuliah &amp; tugasmu</p></div>'
        f'<svg viewBox="0 0 180 170">{wajah}</svg></div>',
        unsafe_allow_html=True)

    kartu = [
        (len(data["mata_kuliah"]), "Mata Kuliah", "#A8E6DA"),
        (len(data["jadwal"]), "Jadwal Kuliah", "#FFC4D8"),
        (len(data["tugas"]) - selesai, "Tugas Aktif", "#C3DAFF"),
        (selesai, "Tugas Selesai", "#FFE393"),
    ]
    kanan.markdown('<div class="grid">' + "".join(
        f'<div class="kartu" style="background:{w}"><b>{n}</b>{label}</div>'
        for n, label, w in kartu) + "</div>", unsafe_allow_html=True)

    utama, samping = st.columns([2.1, 1])

    with utama.container(border=True):
        kalender(data)

    with samping:
        with st.container(border=True):
            st.subheader(f"Jadwal Hari Ini · {nama_hari}")
            hari_itu = sorted(
                (j for j in data["jadwal"] if j.get("hari") == nama_hari),
                key=lambda x: x.get("mulai", ""))
            if not hari_itu:
                st.markdown('<div class="kosong-hari">Kosong hari ini ✨</div>',
                            unsafe_allow_html=True)
            for j in hari_itu:
                st.write(f"**{j.get('mulai')}-{j.get('selesai')}** "
                         f"{j.get('mata_kuliah')} ({j.get('ruang') or '-'})")

        with st.container(border=True):
            st.subheader("Deadline Terdekat")
            dekat = sorted(
                (t for t in data["tugas"] if t.get("status") != "Selesai"
                 and t.get("tenggat", "") >= hari_ini.isoformat()),
                key=lambda t: t["tenggat"])[:5]
            if not dekat:
                st.write("Tidak ada deadline yang akan datang.")
            for t in dekat:
                st.write(f"**{t.get('nama')}** · {t['tenggat']}")
            st.button("＋ Tambah Tugas", type="primary", on_click=_ke_tugas,
                      use_container_width=True)
