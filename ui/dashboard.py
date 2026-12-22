"""Dashboard Akademik: banner, kartu ringkasan, dan kalender."""
import calendar
import math
from datetime import date
from html import escape

import streamlit as st

from ui.jadwal_greedy import daftar_mahasiswa, jadwal_tampil, susun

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
.hero svg{width:46%;max-width:230px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.kartu{padding:14px 20px;min-height:108px;color:#29405F;
 display:flex;justify-content:space-between;align-items:center}
.kartu svg{width:72px;flex-shrink:0}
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


def _mata(x, y, jarak=11, tutup=False):
    """Mata bulat berkilau, atau mata terpejam, plus pipi merona."""
    hasil = ""
    for mx in (x - jarak, x + jarak):
        if tutup:
            hasil += (f'<path d="M{mx-5} {y}q5 5 10 0" fill="none" '
                      'stroke="#3D2F5B" stroke-width="2.5" stroke-linecap="round"/>')
        else:
            hasil += (f'<circle cx="{mx}" cy="{y}" r="4" fill="#3D2F5B"/>'
                      f'<circle cx="{mx+1.3}" cy="{y-1.3}" r="1.3" fill="#fff"/>')
    for px in (x - jarak - 7, x + jarak + 7):
        hasil += f'<ellipse cx="{px}" cy="{y+8}" rx="5" ry="3" fill="#FF7FA8" opacity=".55"/>'
    return hasil


def _senyum(x, y, lebar=9):
    return (f'<path d="M{x-lebar} {y}q{lebar} {lebar} {2*lebar} 0" fill="none" '
            'stroke="#3D2F5B" stroke-width="3" stroke-linecap="round"/>')


def _bintang(x, y, luar, dalam, sudut, warna, tepi="none"):
    titik = []
    for i in range(sudut * 2):
        r = luar if i % 2 == 0 else dalam
        a = math.pi * i / sudut - math.pi / 2
        titik.append(f"{x + r * math.cos(a):.1f},{y + r * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(titik)}" fill="{warna}" stroke="{tepi}" '
            'stroke-width="4" stroke-linejoin="round"/>')


def _maskot_banner():
    gumpal = ('<path d="M22 82Q14 66 32 46Q50 14 72 28Q100 40 98 68Q96 86 62 84'
              'Q30 90 22 82Z" fill="#8FE3CF" stroke="#fff" stroke-width="4"/>'
              + _mata(60, 55) + _senyum(60, 66))
    merah = (_bintang(158, 98, 49, 36, 8, "#FFB8D2", "#fff")
             + _mata(158, 92) + _senyum(158, 105))
    kuning = ('<circle cx="80" cy="145" r="33" fill="#FFDD6E" stroke="#fff" '
              'stroke-width="4"/>' + _mata(80, 137) + _senyum(80, 152, 13))
    kilau = (_bintang(122, 20, 13, 3.5, 4, "#FFC1E0")
             + _bintang(194, 36, 9, 2.5, 4, "#FFE680")
             + _bintang(14, 108, 9, 2.5, 4, "#FFE680")
             + _bintang(30, 136, 13, 3.5, 4, "#FFE680")
             + _bintang(142, 167, 12, 3.5, 4, "#BFD6FF")
             + '<circle cx="150" cy="40" r="4" fill="#BFD6FF"/>'
             + '<circle cx="86" cy="100" r="4" fill="#FFE680"/>'
             + '<circle cx="182" cy="162" r="4" fill="#FFB8D2"/>')
    return (f'<svg viewBox="0 0 215 185">{gumpal}{merah}{kuning}{kilau}</svg>')


def _maskot_kartu(jenis):
    garis = 'stroke-width="3.5" stroke-linejoin="round"'
    if jenis == "kotak":
        isi = (f'<rect x="14" y="12" width="52" height="52" rx="13" fill="#8FE3CF" '
               f'stroke="#3E8F86" {garis} transform="rotate(8 40 38)"/>'
               + _mata(40, 34) + _senyum(40, 46))
    elif jenis == "lambai":
        isi = (f'<rect x="24" y="14" width="48" height="52" rx="13" fill="#FFB0CB" '
               f'stroke="#A8466B" {garis} transform="rotate(-10 48 40)"/>'
               '<path d="M22 42Q6 36 8 18M8 18l-5 -7M8 18l1 -10M8 18l8 -7" '
               'fill="none" stroke="#A8466B" stroke-width="3.5" stroke-linecap="round"/>'
               + _mata(48, 36) + _senyum(48, 48))
    elif jenis == "tawa":
        isi = (f'<circle cx="40" cy="40" r="29" fill="#AFCBFF" stroke="#41649C" {garis}/>'
               + _mata(40, 33, tutup=True)
               + '<path d="M27 45h26q-2 15-13 15t-13-15z" fill="#3D2F5B"/>')
    else:
        isi = (_bintang(40, 43, 36, 19, 5, "#FFDD6E", "#B98A14")
               + _mata(40, 41, 9, tutup=True) + _senyum(40, 49, 6))
    return f'<svg viewBox="0 0 80 80">{isi}</svg>'


def _geser(langkah):
    tahun, bulan = st.session_state["bulan_tampil"]
    total = tahun * 12 + bulan - 1 + langkah
    st.session_state["bulan_tampil"] = (total // 12, total % 12 + 1)


def kalender(data, mahasiswa=None):
    hari_ini = date.today()
    tahun, bulan = st.session_state.setdefault(
        "bulan_tampil", (hari_ini.year, hari_ini.month))

    judul, mundur, maju = st.columns([8, 1, 1])
    judul.subheader(f"Kalender · {BULAN[bulan - 1]} {tahun}")
    mundur.button("‹", on_click=_geser, args=(-1,), key="bulan_mundur")
    maju.button("›", on_click=_geser, args=(1,), key="bulan_maju")

    html = "".join(f"<th>{h[:3]}</th>" for h in HARI)
    html = f"<tr>{html}</tr>"
    jadwal = jadwal_tampil(data, mahasiswa)

    for minggu in calendar.Calendar().monthdatescalendar(tahun, bulan):
        html += "<tr>"
        for tgl in minggu:
            if tgl.month != bulan:
                html += f'<td class="luar">{tgl.day}</td>'
                continue

            isi = f"<b>{tgl.day}</b>"
            for j in sorted(jadwal, key=lambda x: x.get("mulai", "")):
                if j.get("hari") == HARI[tgl.weekday()]:
                    warna = "pink" if j["ditolak"] else "ungu"
                    isi += (f'<div class="chip {warna}">{j["tanda"]}{escape(j.get("mulai", ""))} '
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
    kiri.markdown(
        '<div class="hero"><div><div class="judul">DASHBOARD<br>AKADEMIK</div>'
        '<p>Ringkasan kuliah &amp; tugasmu</p></div>'
        f'{_maskot_banner()}</div>',
        unsafe_allow_html=True)

    kelas = susun(data)["kelas"]
    kartu = [
        (len({k["nama"].casefold() for k in kelas}), "Mata Kuliah", "#A8E6DA", "kotak"),
        (sum(k["hari"] is not None for k in kelas), "Jadwal Kuliah", "#FFC4D8", "lambai"),
        (len(data["tugas"]) - selesai, "Tugas Aktif", "#C3DAFF", "tawa"),
        (selesai, "Tugas Selesai", "#FFE393", "bintang"),
    ]
    kanan.markdown('<div class="grid">' + "".join(
        f'<div class="kartu" style="background:{w}"><div><b>{n}</b>{label}</div>'
        f'{_maskot_kartu(jenis)}</div>'
        for n, label, w, jenis in kartu) + "</div>", unsafe_allow_html=True)

    siapa = st.selectbox(
        "Jadwal milik", ["Semua mahasiswa"] + daftar_mahasiswa(data),
        key="filter_dashboard")
    mahasiswa = None if siapa == "Semua mahasiswa" else siapa

    utama, samping = st.columns([2.1, 1])

    with utama.container(border=True):
        kalender(data, mahasiswa)

    with samping:
        with st.container(border=True):
            st.subheader(f"Jadwal Hari Ini · {nama_hari}")
            hari_itu = sorted(
                (j for j in jadwal_tampil(data, mahasiswa) if j.get("hari") == nama_hari),
                key=lambda x: x.get("mulai", ""))
            if not hari_itu:
                st.markdown('<div class="kosong-hari">Kosong hari ini ✨</div>',
                            unsafe_allow_html=True)
            for j in hari_itu:
                if j["ditolak"]:
                    st.caption("❌ Ditolak:")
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
