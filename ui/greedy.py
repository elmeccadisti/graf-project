"""Tampilan halaman Penjadwalan Greedy (Bento Pastel Layout)."""
from html import escape

import pandas as pd
import streamlit as st

from core.algorithms import (
    greedy_earliest_finish,
    greedy_earliest_start,
    greedy_shortest_duration,
    interval_partitioning,
    welsh_powell_coloring,
)
from ui.input_panel import (
    _format_waktu,
    _muat_dataset_contoh,
    _validasi_dan_buat_aktivitas,
    render_input_panel,
)

ALGORITMA = {
    "Greedy EFT": greedy_earliest_finish,
    "Greedy EST": greedy_earliest_start,
    "Greedy SDF": greedy_shortest_duration,
    "Interval Partitioning": interval_partitioning,
    "Welsh-Powell": welsh_powell_coloring,
}

MASKOT_BANNER = """
<svg viewBox="0 0 180 110" width="165" height="100" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M92 14 L94 20 L100 22 L94 24 L92 30 L90 24 L84 22 L90 20 Z" fill="#FFE169"/>
  <path d="M162 56 L164 60 L168 62 L164 64 L162 68 L160 64 L156 62 L160 60 Z" fill="#FFE169"/>
  <path d="M18 72 L20 76 L24 78 L20 80 L18 84 L16 80 L12 78 L16 76 Z" fill="#FFE169"/>
  <!-- Blob mint -->
  <path d="M36 42 C36 22, 68 18, 76 42 C82 60, 62 72, 46 68 C32 64, 34 54, 36 42 Z" fill="#5CE1B8"/>
  <circle cx="48" cy="44" r="2.5" fill="#183A37"/>
  <circle cx="62" cy="43" r="2.5" fill="#183A37"/>
  <circle cx="43" cy="50" r="3.6" fill="#FF8FB1" opacity="0.75"/>
  <circle cx="67" cy="49" r="3.6" fill="#FF8FB1" opacity="0.75"/>
  <path d="M51 50 Q55 55 59 50" stroke="#183A37" stroke-width="2" stroke-linecap="round"/>
  <!-- Bintang pink -->
  <g transform="translate(126 56)">
    <path d="M0 -24 L8 -12 L22 -14 L15 -1 L24 10 L11 13 L6 25 L-4 16 L-17 20 L-15 7 L-26 -2 L-14 -9 L-14 -22 L-3 -14 Z" fill="#FFA6C8"/>
    <circle cx="-6" cy="-1" r="2.4" fill="#3B1D2A"/>
    <circle cx="6" cy="-1" r="2.4" fill="#3B1D2A"/>
    <circle cx="-11" cy="5" r="3.5" fill="#FF5D8F" opacity="0.55"/>
    <circle cx="11" cy="5" r="3.5" fill="#FF5D8F" opacity="0.55"/>
    <path d="M-4 5 Q0 9 4 5" stroke="#3B1D2A" stroke-width="2" stroke-linecap="round"/>
  </g>
  <!-- Lingkaran kuning -->
  <g transform="translate(76 86)">
    <circle cx="0" cy="0" r="18" fill="#FFE066"/>
    <circle cx="-6" cy="-3" r="2.2" fill="#3B2F2F"/>
    <circle cx="6" cy="-3" r="2.2" fill="#3B2F2F"/>
    <path d="M-6 4 Q0 10 6 4" stroke="#3B2F2F" stroke-width="2" stroke-linecap="round"/>
  </g>
</svg>
"""

MASKOT_KARTU = {
    "kotak": """
        <svg viewBox="0 0 40 40" width="38" height="38" xmlns="http://www.w3.org/2000/svg">
          <rect x="6" y="6" width="28" height="28" rx="9" fill="#5CE1B8" stroke="#1E7D67" stroke-width="1.5"/>
          <circle cx="15" cy="18" r="2" fill="#183A37"/>
          <circle cx="25" cy="18" r="2" fill="#183A37"/>
          <path d="M15 24 Q20 28 25 24" stroke="#183A37" stroke-width="2" stroke-linecap="round" fill="none"/>
        </svg>""",
    "sedih": """
        <svg viewBox="0 0 40 40" width="38" height="38" xmlns="http://www.w3.org/2000/svg">
          <rect x="6" y="6" width="28" height="28" rx="9" fill="#FF9FC0" stroke="#C44D78" stroke-width="1.5"/>
          <circle cx="15" cy="17" r="2" fill="#3B1D2A"/>
          <circle cx="25" cy="17" r="2" fill="#3B1D2A"/>
          <path d="M15 26 Q20 22 25 26" stroke="#3B1D2A" stroke-width="2" stroke-linecap="round" fill="none"/>
        </svg>""",
    "tawa": """
        <svg viewBox="0 0 40 40" width="38" height="38" xmlns="http://www.w3.org/2000/svg">
          <circle cx="20" cy="20" r="15" fill="#8CC2FF" stroke="#3A6FB5" stroke-width="1.5"/>
          <path d="M12 17 Q14.5 14 17 17" stroke="#1B2A4A" stroke-width="2" stroke-linecap="round" fill="none"/>
          <path d="M23 17 Q25.5 14 28 17" stroke="#1B2A4A" stroke-width="2" stroke-linecap="round" fill="none"/>
          <path d="M14 22 Q20 29 26 22 Z" fill="#1B2A4A"/>
        </svg>""",
    "bintang": """
        <svg viewBox="0 0 40 40" width="38" height="38" xmlns="http://www.w3.org/2000/svg">
          <path d="M20 4 L24.5 13.5 L35 14.5 L27 21.8 L29.2 32 L20 26.8 L10.8 32 L13 21.8 L5 14.5 L15.5 13.5 Z" fill="#FFE066" stroke="#B88E1A" stroke-width="1.5" stroke-linejoin="round"/>
          <circle cx="16" cy="19" r="1.8" fill="#3B2F2F"/>
          <circle cx="24" cy="19" r="1.8" fill="#3B2F2F"/>
          <path d="M17 23 Q20 26 23 23" stroke="#3B2F2F" stroke-width="1.8" stroke-linecap="round" fill="none"/>
        </svg>""",
}

GAYA_GREEDY = """<style>
.g-hero {
  display:flex; align-items:center; justify-content:space-between; gap:1rem;
  padding:1.35rem 1.7rem; border-radius:22px; min-height:178px;
  background:linear-gradient(125deg,#6F62F6 0%,#907EFF 65%,#A794FF 100%);
  box-shadow:0 12px 28px rgba(111,98,246,0.20); color:#fff; margin-bottom:1rem;
}
.g-judul { font-size:1.75rem; font-weight:800; line-height:1.12; margin:0 0 0.35rem 0; }
.g-hero p { margin:0; font-size:0.9rem; color:rgba(255,255,255,0.92); }
.g-grid {
  display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:0.85rem; margin-bottom:1rem;
}
.g-kartu {
  display:flex; align-items:center; justify-content:space-between; gap:0.6rem;
  padding:1rem 1.15rem; border-radius:20px; min-height:83px;
  box-shadow:0 6px 18px rgba(111,98,246,0.08); color:#1E1B2E;
}
.g-kartu b { display:block; font-size:1.55rem; font-weight:800; line-height:1.1; }
.g-kartu span { font-size:0.82rem; font-weight:700; opacity:0.82; }
.tl { overflow-x:auto; padding-top:0.25rem; }
.tl-isi { min-width:580px; }
.tl-baris { display:flex; border-top:1px solid #ECE7F7; min-height:48px; }
.tl-nama {
  width:110px; flex-shrink:0; padding:12px 6px; font-weight:700; font-size:.82rem;
  overflow:hidden; white-space:nowrap; text-overflow:ellipsis; color:#1E1B2E;
}
.tl-jalur { flex:1; position:relative; margin-right:24px; }
.tl-bar {
  position:absolute; top:5px; bottom:5px; border-radius:9px; padding:3px 8px;
  display:flex; flex-direction:column; justify-content:center;
  font-size:.69rem; line-height:1.2; overflow:hidden; white-space:nowrap;
  text-overflow:ellipsis; color:#1E1B2E;
}
.tl-bar b { font-size:.74rem; }
.ok { background:#A3E8DC; border:1px solid #45C4AE; }
.no { background:#FFC8DC; border:1px solid #F27AA3; }
.tl-jam { position:absolute; transform:translateX(-50%); font-size:.72rem; top:12px; color:#6B6580; font-weight:600; }
.donat {
  width:88px; height:88px; border-radius:50%; display:flex; flex-shrink:0;
  align-items:center; justify-content:center;
}
.donat span {
  width:58px; height:58px; border-radius:50%; background:#fff; color:#1E1B2E;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  font-weight:800; font-size:1.1rem; line-height:1;
}
.donat small { font-size:0.62rem; font-weight:600; color:#6B6580; }
.baris-donat { display:flex; gap:14px; align-items:center; margin-top:0.35rem; }
.stat-angka { font-size:1.05rem; font-weight:800; line-height:1.15; }
.stat-label { font-size:0.76rem; color:#6B6580; font-weight:600; }
.langkah { border-radius:10px; padding:7px 10px; margin-bottom:6px; font-size:.82rem; font-weight:600; color:#1E1B2E; }
</style>"""


def _hitung_stat(hasil):
    """Hitung ringkasan statistik mandiri agar aman dari perbedaan schema core.stats."""
    if not hasil:
        return {
            "diterima": 0,
            "ditolak": 0,
            "durasi_menit": 0,
            "utilisasi": 0.0,
        }
    semua = hasil.accepted + hasil.rejected
    durasi = sum(a.duration for a in hasil.accepted)
    rentang = (max(a.end for a in semua) - min(a.start for a in semua)) if semua else 0
    jml_ruang = len(set(hasil.rooms.values())) if hasil.rooms else 1
    kapasitas = rentang * jml_ruang
    return {
        "diterima": len(hasil.accepted),
        "ditolak": len(hasil.rejected),
        "durasi_menit": durasi,
        "utilisasi": (durasi / kapasitas * 100) if kapasitas else 0.0,
    }


def _simpan_kegiatan(aktivitas):
    st.session_state["activities_data"] = [
        {
            "name": a.name,
            "start": _format_waktu(a.start),
            "end": _format_waktu(a.end),
            "weight": a.weight,
        }
        for a in aktivitas
    ]


def _muat_contoh():
    try:
        _simpan_kegiatan(_validasi_dan_buat_aktivitas(_muat_dataset_contoh()))
    except Exception as error:
        st.session_state["pesan_tambah"] = f"Gagal memuat contoh: {error}"


def _timeline(hasil):
    semua = sorted(hasil.accepted + hasil.rejected, key=lambda a: (a.start, a.end, a.name))
    awal = min(a.start for a in semua) // 60 * 60
    akhir = -(-max(a.end for a in semua) // 60) * 60
    lebar = max(akhir - awal, 60)
    diterima = {a.name for a in hasil.accepted}

    lompat = 60 if lebar <= 600 else 120
    jam = "".join(
        f'<span class="tl-jam" style="left:{(m - awal) / lebar * 100}%">{m // 60:02d}:00</span>'
        for m in range(awal, akhir + 1, lompat)
    )
    html = (
        '<div class="tl-baris" style="border:0;min-height:34px;">'
        f'<div class="tl-nama"></div><div class="tl-jalur">{jam}</div></div>'
    )

    for a in semua:
        ok = a.name in diterima
        status = "Diterima" if ok else "Ditolak (Bentrok)"
        if hasil.rooms and a.name in hasil.rooms:
            status = f"Ruangan {hasil.rooms[a.name]}"
        nama = escape(a.name)
        teks = f"{_format_waktu(a.start)}–{_format_waktu(a.end)} · {status}"
        kiri = (a.start - awal) / lebar * 100
        panjang = max(a.duration / lebar * 100, 4)
        html += (
            f'<div class="tl-baris"><div class="tl-nama" title="{nama}">{nama}</div>'
            f'<div class="tl-jalur"><div class="tl-bar {"ok" if ok else "no"}" '
            f'title="{nama} ({teks})" style="left:{kiri}%;width:{panjang}%">'
            f'<b>{nama}</b>{teks}</div></div></div>'
        )

    st.markdown(f'<div class="tl"><div class="tl-isi">{html}</div></div>', unsafe_allow_html=True)


def _kartu(tempat, stat):
    jam = stat["durasi_menit"] / 60
    teks_jam = f"{jam:g} Jam" if jam == round(jam, 1) else f"{jam:.1f} Jam"
    daftar = [
        (stat["diterima"], "Diterima", "#A3E8DC", "kotak"),
        (stat["ditolak"], "Ditolak", "#FFC8DC", "sedih"),
        (teks_jam, "Durasi Terpakai", "#BDD6FF", "tawa"),
        (f"{stat['utilisasi']:.0f}%", "Utilisasi", "#FFE794", "bintang"),
    ]
    tempat.markdown(
        '<div class="g-grid">'
        + "".join(
            f'<div class="g-kartu" style="background:{warna}">'
            f'<div><b>{n}</b><span>{label}</span></div>{MASKOT_KARTU[jenis]}</div>'
            for n, label, warna, jenis in daftar
        )
        + "</div>",
        unsafe_allow_html=True,
    )


def _samping(hasil, nama_algoritma):
    if not hasil:
        with st.container(border=True):
            st.subheader("Proporsi Status")
            st.caption("Belum ada data kegiatan.")
            st.markdown(
                '<div class="baris-donat">'
                '<div class="donat" style="background:#EAE6F5"><span>0<small>Total</small></span></div>'
                '<div><div class="stat-angka">0%</div><div class="stat-label">Diterima (0)</div></div>'
                '<div><div class="stat-angka">0%</div><div class="stat-label">Ditolak (0)</div></div>'
                '</div>',
                unsafe_allow_html=True,
            )
        with st.container(border=True):
            st.subheader("Alasan per Langkah")
            st.info("Klik **＋ Tambah** atau **Load Contoh** untuk melihat langkah keputusan.")
        return

    terima, tolak = len(hasil.accepted), len(hasil.rejected)
    total = terima + tolak
    persen = (terima / total * 100) if total else 0

    with st.container(border=True):
        st.subheader("Proporsi Status")
        st.markdown(
            '<div class="baris-donat">'
            f'<div class="donat" style="background:conic-gradient(#4CD3B8 {persen}%,#FF7AA2 0)">'
            f'<span>{total}<small>Total</small></span></div>'
            f'<div><div class="stat-angka" style="color:#16806D">{persen:.1f}%</div>'
            f'<div class="stat-label">Diterima ({terima})</div></div>'
            f'<div><div class="stat-angka" style="color:#C73E6B">{100 - persen:.1f}%</div>'
            f'<div class="stat-label">Ditolak ({tolak})</div></div>'
            '</div>',
            unsafe_allow_html=True,
        )

    with st.container(border=True):
        st.subheader("Alasan per Langkah")
        st.caption(f"Analisis keputusan {nama_algoritma}")
        for nomor, s in enumerate(hasil.steps[:3], 1):
            ok = s.decision == "accepted"
            st.markdown(
                f'<div class="langkah {"ok" if ok else "no"}">Langkah {nomor} · '
                f'{escape(s.activity.name)} {"diterima" if ok else "bentrok"}</div>',
                unsafe_allow_html=True,
            )
        with st.popover("Lihat Semua Langkah", use_container_width=True):
            for nomor, s in enumerate(hasil.steps, 1):
                ikon = "✅" if s.decision == "accepted" else "❌"
                st.write(f"{ikon} **Langkah {nomor}.** {s.reason}")


def halaman_greedy():
    st.markdown(GAYA_GREEDY, unsafe_allow_html=True)

    atas = st.container()
    bawah = st.container()

    # Diproses lebih dulu agar kartu dan timeline memakai data terbaru
    with bawah:
        with st.expander("Kelola data kegiatan (form, impor CSV/JSON, edit tabel, reset)"):
            aktivitas, _ = render_input_panel(tampil_algoritma=False)

    with atas:
        kiri, kanan = st.columns([1.08, 1], gap="medium")
        kiri.markdown(
            '<div class="g-hero"><div><div class="g-judul">PENJADWALAN<br>GREEDY</div>'
            '<p>Greedy Earliest Finish Time & Teori Graf</p></div>'
            f'{MASKOT_BANNER}</div>',
            unsafe_allow_html=True,
        )
        tempat_kartu = kanan.empty()

        utama, samping = st.columns([2.25, 1], gap="medium")
        with utama.container(border=True):
            judul, pilih, tambah, contoh = st.columns([1.6, 1.25, 0.95, 1.15])
            judul.subheader("Timeline Jadwal")
            nama_algoritma = pilih.selectbox(
                "Algoritma",
                list(ALGORITMA),
                label_visibility="collapsed",
                key="algoritma_greedy",
            )
            with tambah.popover("＋ Tambah", use_container_width=True):
                with st.form("form_cepat", clear_on_submit=True):
                    b_nama = st.text_input("Nama Kegiatan", placeholder="Mis. Rapat Tim")
                    b_mulai = st.time_input("Mulai", pd.Timestamp("09:00").time())
                    b_selesai = st.time_input("Selesai", pd.Timestamp("10:00").time())
                    simpan = st.form_submit_button("Simpan", type="primary", use_container_width=True)
                    if simpan:
                        daftar = st.session_state.setdefault("activities_data", [])
                        bersih = b_nama.strip()
                        if not bersih:
                            st.session_state["pesan_tambah"] = "Nama kegiatan wajib diisi."
                        elif b_selesai <= b_mulai:
                            st.session_state["pesan_tambah"] = "Jam selesai harus setelah jam mulai."
                        elif any(d["name"].casefold() == bersih.casefold() for d in daftar):
                            st.session_state["pesan_tambah"] = f"Kegiatan '{bersih}' sudah ada."
                        else:
                            daftar.append({
                                "name": bersih,
                                "start": b_mulai.strftime("%H:%M"),
                                "end": b_selesai.strftime("%H:%M"),
                                "weight": 1,
                            })
                            st.rerun()

            contoh.button(
                "↻ Load Contoh",
                on_click=_muat_contoh,
                key="contoh_cepat",
                use_container_width=True,
            )

            if "pesan_tambah" in st.session_state:
                st.error(st.session_state.pop("pesan_tambah"))

            hasil = None
            if aktivitas:
                try:
                    hasil = ALGORITMA[nama_algoritma](aktivitas)
                except ValueError as error:
                    st.error(f"Data kegiatan bermasalah: {error}")

            if hasil:
                _timeline(hasil)
            else:
                st.info("Belum ada kegiatan. Klik **＋ Tambah** atau **Load Contoh** untuk mencoba.")

        _kartu(tempat_kartu, _hitung_stat(hasil))

        with samping:
            _samping(hasil, nama_algoritma)

    if aktivitas:
        with bawah.expander("Perbandingan Algoritma"):
            baris = []
            for nama, fungsi in ALGORITMA.items():
                h = fungsi(aktivitas)
                baris.append({
                    "Algoritma": nama,
                    "Diterima": len(h.accepted),
                    "Ditolak": len(h.rejected),
                    "Ruangan": len(set(h.rooms.values())) if h.rooms else 1,
                })
            tabel = pd.DataFrame(baris)
            st.dataframe(tabel, use_container_width=True, hide_index=True)
            st.bar_chart(tabel.set_index("Algoritma")[["Diterima"]])
            st.caption(
                "Interval Partitioning dan Welsh-Powell memakai banyak ruangan, "
                "jadi jumlah diterimanya tidak bisa dibandingkan langsung dengan algoritma satu ruangan."
            )
