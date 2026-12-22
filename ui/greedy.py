"""Tampilan halaman Penjadwalan Greedy."""
from html import escape

import pandas as pd
import streamlit as st

from core.algorithms import (
    greedy_earliest_finish, greedy_earliest_start, greedy_shortest_duration,
    interval_partitioning, welsh_powell_coloring,
)
from core.stats import compute_stats
from ui.dashboard import GAYA, _maskot_banner, _maskot_kartu
from ui.input_panel import (
    _format_waktu, _muat_dataset_contoh, _validasi_dan_buat_aktivitas,
    render_input_panel,
)

ALGORITMA = {
    "Greedy EFT": greedy_earliest_finish,
    "Greedy EST": greedy_earliest_start,
    "Greedy SDF": greedy_shortest_duration,
    "Interval Partitioning": interval_partitioning,
    "Welsh-Powell": welsh_powell_coloring,
}

GAYA_GREEDY = """<style>
.tl{overflow-x:auto}.tl-isi{min-width:620px}
.tl-baris{display:flex;border-top:1px solid #E4E0F0;min-height:40px}
.tl-nama{width:110px;flex-shrink:0;padding:10px 4px;font-weight:700;font-size:.8rem;
 overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.tl-jalur{flex:1;position:relative;margin-right:24px}
.tl-bar{position:absolute;top:4px;bottom:4px;border-radius:7px;padding:1px 6px;
 font-size:.68rem;line-height:1.3;overflow:hidden;white-space:nowrap;color:#29233F}
.ok{background:#A8E6DA;border:1px solid #4DBFA8}
.no{background:#FFC4D8;border:1px solid #F27AA3}
.tl-jam{position:absolute;transform:translateX(-50%);font-size:.72rem;top:8px}
.donat{width:92px;height:92px;border-radius:50%;display:flex;flex-shrink:0;
 align-items:center;justify-content:center}
.donat span{width:62px;height:62px;border-radius:50%;background:#fff;color:#29233F;
 display:flex;align-items:center;justify-content:center;font-weight:800}
.baris-donat{display:flex;gap:16px;align-items:center;margin-bottom:1rem}
.langkah{border-radius:7px;padding:5px 9px;margin-bottom:6px;font-size:.82rem;
 color:#29233F}
</style>"""


def _simpan_kegiatan(aktivitas):
    st.session_state["activities_data"] = [
        {"name": a.name, "start": _format_waktu(a.start),
         "end": _format_waktu(a.end), "weight": a.weight}
        for a in aktivitas
    ]


def _muat_contoh():
    _simpan_kegiatan(_validasi_dan_buat_aktivitas(_muat_dataset_contoh()))


def _tambah():
    nama = st.session_state["baru_nama"].strip()
    mulai = st.session_state["baru_mulai"]
    selesai = st.session_state["baru_selesai"]
    daftar = st.session_state.setdefault("activities_data", [])

    if not nama:
        st.session_state["pesan_tambah"] = "Nama kegiatan wajib diisi."
    elif selesai <= mulai:
        st.session_state["pesan_tambah"] = "Jam selesai harus setelah jam mulai."
    elif any(d["name"].casefold() == nama.casefold() for d in daftar):
        st.session_state["pesan_tambah"] = f"Kegiatan '{nama}' sudah ada."
    else:
        daftar.append({"name": nama, "start": mulai.strftime("%H:%M"),
                       "end": selesai.strftime("%H:%M"), "weight": 1})


def _timeline(hasil):
    semua = sorted(hasil.accepted + hasil.rejected,
                   key=lambda a: (a.start, a.end, a.name))
    awal = min(a.start for a in semua) // 60 * 60
    akhir = -(-max(a.end for a in semua) // 60) * 60
    lebar = akhir - awal
    diterima = {a.name for a in hasil.accepted}

    lompat = 60 if lebar <= 600 else 120
    jam = "".join(
        f'<span class="tl-jam" style="left:{(m - awal) / lebar * 100}%">'
        f"{m // 60:02d}:00</span>"
        for m in range(awal, akhir + 1, lompat))
    html = (f'<div class="tl-baris" style="border:0"><div class="tl-nama"></div>'
            f'<div class="tl-jalur">{jam}</div></div>')

    for a in semua:
        ok = a.name in diterima
        status = "Diterima" if ok else "Ditolak (Bentrok)"
        if hasil.rooms:
            status = f"Ruangan {hasil.rooms[a.name]}"
        nama = escape(a.name)
        teks = f"{_format_waktu(a.start)}-{_format_waktu(a.end)} · {status}"
        html += (
            f'<div class="tl-baris"><div class="tl-nama">{nama}</div>'
            f'<div class="tl-jalur"><div class="tl-bar {"ok" if ok else "no"}" '
            f'title="{nama} {teks}" style="left:{(a.start - awal) / lebar * 100}%;'
            f'width:{a.duration / lebar * 100}%"><b>{nama}</b><br>{teks}</div>'
            "</div></div>")

    st.markdown(f'<div class="tl"><div class="tl-isi">{html}</div></div>',
                unsafe_allow_html=True)


def _kartu(tempat, stat):
    jam = stat["total_used_minutes"] / 60
    daftar = [
        (stat["total_accepted"], "Diterima", "#A8E6DA", "kotak"),
        (stat["total_rejected"], "Ditolak", "#FFC4D8", "sedih"),
        (f"{jam:g} Jam" if jam == round(jam, 1) else f"{jam:.1f} Jam",
         "Durasi Terpakai", "#C3DAFF", "tawa"),
        (f"{stat['utilization_pct']:.0f}%", "Utilisasi", "#FFE393", "bintang"),
    ]
    tempat.markdown('<div class="grid">' + "".join(
        f'<div class="kartu" style="background:{warna}"><div><b>{n}</b>{label}</div>'
        f"{_maskot_kartu(jenis)}</div>"
        for n, label, warna, jenis in daftar) + "</div>", unsafe_allow_html=True)


def _samping(hasil, nama_algoritma):
    terima, tolak = len(hasil.accepted), len(hasil.rejected)
    total = terima + tolak
    persen = terima / total * 100

    with st.container(border=True):
        st.subheader("Proporsi Status")
        st.markdown(
            '<div class="baris-donat"><div class="donat" style="background:'
            f'conic-gradient(#4DBFA8 {persen}%,#F27AA3 0)"><span>{total}</span></div>'
            f'<div><b>{persen:.1f}%</b><br>Diterima ({terima})</div>'
            f'<div><b>{100 - persen:.1f}%</b><br>Ditolak ({tolak})</div></div>',
            unsafe_allow_html=True)

    with st.container(border=True):
        st.subheader("Alasan per Langkah")
        st.caption(f"Analisis keputusan {nama_algoritma}")
        for nomor, s in enumerate(hasil.steps[:3], 1):
            ok = s.decision == "accepted"
            st.markdown(
                f'<div class="langkah {"ok" if ok else "no"}">Langkah {nomor} · '
                f'{escape(s.activity.name)} {"diterima" if ok else "bentrok"}</div>',
                unsafe_allow_html=True)
        with st.popover("Lihat Semua Langkah", use_container_width=True):
            for nomor, s in enumerate(hasil.steps, 1):
                ikon = "✅" if s.decision == "accepted" else "❌"
                st.write(f"{ikon} **Langkah {nomor}.** {s.reason}")


def halaman_greedy():
    st.markdown(GAYA + GAYA_GREEDY, unsafe_allow_html=True)
    atas = st.container()
    bawah = st.container()

    # Diproses lebih dulu agar kartu dan timeline memakai data terbaru
    with bawah:
        with st.expander("Kelola data kegiatan (form, impor, edit, reset)"):
            aktivitas, _ = render_input_panel(tampil_algoritma=False)

    with atas:
        kiri, kanan = st.columns(2)
        kiri.markdown(
            '<div class="hero"><div><div class="judul">PENJADWALAN<br>GREEDY</div>'
            "<p>Greedy Earliest Finish Time &amp; Teori Graf</p></div>"
            f"{_maskot_banner()}</div>", unsafe_allow_html=True)
        tempat_kartu = kanan.empty()

        utama, samping = st.columns([2.3, 1])
        with utama.container(border=True):
            judul, pilih, tambah, contoh = st.columns([1.5, 1.3, 1, 1.2])
            judul.subheader("Timeline Jadwal")
            nama_algoritma = pilih.selectbox(
                "Algoritma", list(ALGORITMA), label_visibility="collapsed",
                key="algoritma_greedy")
            with tambah.popover("＋ Tambah", use_container_width=True):
                with st.form("form_cepat", clear_on_submit=True):
                    st.text_input("Nama Kegiatan", key="baru_nama")
                    st.time_input("Mulai", pd.Timestamp("09:00").time(),
                                  key="baru_mulai")
                    st.time_input("Selesai", pd.Timestamp("10:00").time(),
                                  key="baru_selesai")
                    st.form_submit_button("Simpan", type="primary",
                                          on_click=_tambah)
            contoh.button("↻ Load Contoh", on_click=_muat_contoh,
                          key="contoh_cepat", use_container_width=True)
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
                st.info("Belum ada kegiatan. Klik **Tambah** atau **Load Contoh**.")

        _kartu(tempat_kartu, compute_stats(hasil) if hasil else
               {"total_accepted": 0, "total_rejected": 0,
                "total_used_minutes": 0, "utilization_pct": 0})

        if hasil:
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
                "jadi jumlah diterimanya tidak bisa dibandingkan langsung.")
