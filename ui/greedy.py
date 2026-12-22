"""Tampilan halaman Penjadwalan Greedy (ukuran & tema identik dengan Dashboard Akademik)."""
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
from ui.dashboard import GAYA, HARI, _maskot_banner, _maskot_kartu
from ui.jadwal_greedy import aktivitas_hari, daftar_mahasiswa, jadwal_tampil
from ui.penyimpanan import sinkronkan_data
from ui.input_panel import (
    _format_waktu,
    _muat_dataset_contoh,
    _validasi_dan_buat_aktivitas,
    cari_bentrok,
    render_input_panel,
)

ALGORITMA = {
    "Greedy EFT": greedy_earliest_finish,
    "Greedy EST": greedy_earliest_start,
    "Greedy SDF": greedy_shortest_duration,
    "Interval Partitioning": interval_partitioning,
    "Welsh-Powell": welsh_powell_coloring,
}

# CSS khusus Timeline, Donat, dan Langkah (Hero & Kartu KPI memakai GAYA dari ui.dashboard)
GAYA_GREEDY = """<style>
.tl { overflow-x:auto; padding-top:0.25rem; }
.tl-isi { min-width:580px; }
.tl-baris { display:flex; border-top:1px solid #ECE7F7; min-height:48px; }
.tl-nama {
  width:110px; flex-shrink:0; padding:12px 6px; font-weight:700; font-size:.82rem;
  overflow:hidden; white-space:nowrap; text-overflow:ellipsis; color:#29233F;
}
.tl-jalur { flex:1; position:relative; margin-right:24px; }
.tl-bar {
  position:absolute; top:5px; bottom:5px; border-radius:9px; padding:3px 8px;
  display:flex; flex-direction:column; justify-content:center;
  font-size:.69rem; line-height:1.2; overflow:hidden; white-space:nowrap;
  text-overflow:ellipsis; color:#29233F;
}
.tl-bar b { font-size:.74rem; }
.ok { background:#A8E6DA; border:1px solid #4DBFA8; }
.no { background:#FFC4D8; border:1px solid #F27AA3; }
.tl-jam {
  position:absolute; transform:translateX(-50%); font-size:.72rem;
  top:12px; color:#6B6580; font-weight:600;
}
.donat {
  width:88px; height:88px; border-radius:50%; display:flex; flex-shrink:0;
  align-items:center; justify-content:center;
}
.donat span {
  width:58px; height:58px; border-radius:50%; background:#fff; color:#29233F;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  font-weight:800; font-size:1.1rem; line-height:1;
}
.donat small { font-size:0.62rem; font-weight:600; color:#6B6580; }
.baris-donat { display:flex; gap:14px; align-items:center; margin-top:0.35rem; }
.stat-angka { font-size:1.05rem; font-weight:800; line-height:1.15; }
.stat-label { font-size:0.76rem; color:#6B6580; font-weight:600; }
.langkah {
  border-radius:10px; padding:7px 10px; margin-bottom:6px;
  font-size:.82rem; font-weight:600; color:#29233F;
}
</style>"""


def _hitung_stat(hasil):
    """Hitung ringkasan statistik langsung dari ScheduleResult."""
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
        (stat["diterima"], "Diterima", "#A8E6DA", "kotak"),
        (stat["ditolak"], "Ditolak", "#FFC4D8", "lambai"),
        (teks_jam, "Durasi Terpakai", "#C3DAFF", "tawa"),
        (f"{stat['utilisasi']:.0f}%", "Utilisasi", "#FFE393", "bintang"),
    ]
    tempat.markdown(
        '<div class="grid">'
        + "".join(
            f'<div class="kartu" style="background:{w}"><div><b>{n}</b>{label}</div>'
            f'{_maskot_kartu(jenis)}</div>'
            for n, label, w, jenis in daftar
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
            st.info("Tambahkan data untuk melihat langkah keputusan.")
        return

    terima, tolak = len(hasil.accepted), len(hasil.rejected)
    total = terima + tolak
    persen = (terima / total * 100) if total else 0

    with st.container(border=True):
        st.subheader("Proporsi Status")
        st.markdown(
            '<div class="baris-donat">'
            f'<div class="donat" style="background:conic-gradient(#4DBFA8 {persen}%,#F27AA3 0)">'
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


def _salin_kuliah(data):
    """Menyalin data tersimpan dari browser dengan struktur yang lengkap."""
    data = data if isinstance(data, dict) else {}
    hasil = {
        kunci: [dict(i) for i in data.get(kunci, []) if isinstance(i, dict)]
        for kunci in ("mata_kuliah", "jadwal", "tugas")
    }
    if isinstance(data.get("pengaturan"), dict):
        hasil["pengaturan"] = dict(data["pengaturan"])
    return hasil


def halaman_greedy():
    # Pakai GAYA yang sama persis dengan Dashboard Akademik
    st.markdown(GAYA + GAYA_GREEDY, unsafe_allow_html=True)

    if "academic_data" not in st.session_state:
        if not sinkronkan_data(_salin_kuliah):
            return

    sumber = st.radio(
        "Sumber data", ["Jadwal Kuliah", "Input manual"],
        horizontal=True, key="sumber_greedy",
    )
    dari_kuliah = sumber == "Jadwal Kuliah"

    # Jadwal kuliah yang tidak boleh ditabrak oleh kegiatan input manual.
    kuliah = []
    tersimpan = st.session_state["academic_data"]
    if not dari_kuliah and daftar_mahasiswa(tersimpan):
        k1, k2 = st.columns(2)
        pemilik = k1.selectbox(
            "Kegiatan milik", daftar_mahasiswa(tersimpan), key="mhs_manual")
        hari_manual = k2.selectbox(
            "Hari kegiatan", HARI,
            index=pd.Timestamp.now(tz="Asia/Jakarta").weekday(), key="hari_manual")
        kuliah = [
            {"name": f"Kuliah {j['mata_kuliah']}", "start": j["mulai"], "end": j["selesai"]}
            for j in jadwal_tampil(tersimpan, pemilik)
            if j["hari"] == hari_manual and not j["ditolak"]
        ]
        st.caption(
            f"Kuliah {pemilik} hari {hari_manual}: "
            + (", ".join(f"{k['name']} ({k['start']}-{k['end']})" for k in kuliah)
               or "tidak ada"))

    atas = st.container()
    bawah = st.container()

    if dari_kuliah:
        with bawah:
            data = st.session_state["academic_data"]
            k1, k2 = st.columns(2)
            siapa = k1.selectbox("Mahasiswa", daftar_mahasiswa(data), key="mhs_greedy")
            hari = k2.selectbox(
                "Hari", HARI, index=pd.Timestamp.now(tz="Asia/Jakarta").weekday(),
                key="hari_greedy",
            )
            aktivitas = (aktivitas_hari(jadwal_tampil(data, siapa), hari)
                         if siapa else [])
    else:
        with bawah:
            with st.expander("Kelola data kegiatan (form, impor CSV/JSON, edit tabel, reset)"):
                aktivitas, _ = render_input_panel(tampil_algoritma=False, kuliah=kuliah)

    # Cek juga kegiatan dari tabel, impor file, atau Load Contoh.
    tabrakan = [
        f"'{a.name}' dengan {k['name']} ({k['start']}-{k['end']})"
        for a in aktivitas
        for k in kuliah
        if _format_waktu(a.start) < k["end"] and k["start"] < _format_waktu(a.end)
    ]
    if tabrakan:
        st.warning(
            "Kegiatan menabrak jadwal kuliah, silakan ganti jamnya: "
            + ", ".join(tabrakan[:5]))

    with atas:
        # Rasio [1, 1] sama persis dengan ui/dashboard.py
        kiri, kanan = st.columns([1, 1])
        kiri.markdown(
            '<div class="hero"><div><div class="judul">PENJADWALAN<br>GREEDY</div>'
            '<p>Greedy Earliest Finish Time & Teori Graf</p></div>'
            f'{_maskot_banner()}</div>',
            unsafe_allow_html=True,
        )
        tempat_kartu = kanan.empty()

        # Rasio [2.1, 1] sama persis dengan ui/dashboard.py
        utama, samping = st.columns([2.1, 1])
        with utama.container(border=True):
            judul, pilih, tambah, contoh = st.columns([1.6, 1.25, 0.95, 1.15])
            judul.subheader("Timeline Jadwal")
            nama_algoritma = pilih.selectbox(
                "Algoritma",
                list(ALGORITMA),
                label_visibility="collapsed",
                key="algoritma_greedy",
            )
            if not dari_kuliah:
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
                            elif lawan := cari_bentrok(daftar + kuliah, b_mulai, b_selesai):
                                st.session_state["pesan_tambah"] = (
                                    f"Bertabrakan dengan '{lawan['name']}' "
                                    f"({lawan['start']}-{lawan['end']}). Silakan ganti jamnya.")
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
                st.info(
                    "Belum ada jadwal kuliah di hari ini. Isi lewat menu Kelola Kuliah."
                    if dari_kuliah else
                    "Belum ada kegiatan. Klik **＋ Tambah** atau **Load Contoh** untuk mencoba."
                )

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
