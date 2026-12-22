from datetime import date, datetime, time, timedelta
from uuid import uuid4

import pandas as pd
import streamlit as st

from ui.dashboard import GAYA, dashboard, kalender
from ui.jadwal_greedy import (
    daftar_mahasiswa, hari_kuliah, kunci_kelas, lengkap,
    menit, pengaturan, status, susun,
)
from ui.penyimpanan import sinkronkan_data


DATA_KOSONG = {
    "mata_kuliah": [],
    "jadwal": [],
    "tugas": [],
}

HARI = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
]


def _salin_data(data):
    """Memvalidasi dan menyalin struktur data agar tidak berbagi referensi."""
    hasil = {
        "mata_kuliah": [],
        "jadwal": [],
        "tugas": [],
    }

    if not isinstance(data, dict):
        return hasil

    if isinstance(data.get("pengaturan"), dict):
        hasil["pengaturan"] = dict(data["pengaturan"])

    for kunci in ("mata_kuliah", "jadwal", "tugas"):
        nilai = data.get(kunci, [])

        if isinstance(nilai, list):
            hasil[kunci] = [
                dict(item)
                for item in nilai
                if isinstance(item, dict)
            ]

    return hasil


def _simpan(data):
    """Menyimpan ke sesi; penulisan ke browser dilakukan sinkronkan_data."""
    st.session_state["academic_data"] = _salin_data(data)
    return True


def _format_tanggal(nilai):
    if isinstance(nilai, date):
        return nilai.isoformat()
    return str(nilai)


def _judul_halaman(judul, deskripsi):
    st.title(judul)
    st.caption(deskripsi)


def _buat_id():
    return str(uuid4())


KOLOM_CSV = ["mahasiswa", "nama", "kode", "sks", "dosen", "kelas",
             "hari", "mulai", "selesai", "ruang"]


def _tambah_mata_kuliah(data, isian):
    """Memvalidasi satu isian. Mengembalikan pesan kesalahan atau None."""
    isian = {k: str(isian.get(k, "")).strip() for k in KOLOM_CSV}
    if not isian["mahasiswa"] or not isian["nama"]:
        return "Nama mahasiswa dan nama mata kuliah wajib diisi."
    isian["hari"] = isian["hari"].title()
    if isian["hari"] not in HARI:
        return f"Hari '{isian['hari']}' tidak dikenal."
    try:
        isian["sks"] = int(float(isian["sks"]))
        mulai, selesai = menit(isian["mulai"]), menit(isian["selesai"])
    except ValueError:
        return "SKS harus angka dan jam berformat HH:MM."
    if not 1 <= isian["sks"] <= 6 or not 0 <= mulai < selesai <= 24 * 60:
        return "SKS harus 1-6 dan jam selesai harus setelah jam mulai."

    for lama in data["mata_kuliah"]:
        if (lengkap(lama)
                and lama["mahasiswa"].casefold() == isian["mahasiswa"].casefold()
                and lama["nama"].casefold() == isian["nama"].casefold()):
            return f"{isian['mahasiswa']} sudah mengambil {isian['nama']}."

    # Kelas yang sama harus punya SKS, dosen, hari, dan jam yang sama.
    for lama in data["mata_kuliah"]:
        if lengkap(lama) and kunci_kelas(lama) == kunci_kelas(isian):
            for k in ("nama", "kelas", "kode", "sks", "dosen", "hari",
                      "mulai", "selesai", "ruang"):
                isian[k] = lama.get(k, "")
            break

    data["mata_kuliah"].append({"id": _buat_id(), **isian})
    return None


def _halaman_mata_kuliah(data):

    with st.form("form_mata_kuliah"):
        mahasiswa = st.text_input("Nama Mahasiswa")
        nama = st.text_input("Nama Mata Kuliah")
        k1, k2, k3 = st.columns(3)
        kode = k1.text_input("Kode Mata Kuliah")
        kelas = k2.text_input("Kelas", value="A")
        sks = k3.number_input("Jumlah SKS", min_value=1, max_value=6, value=3)
        dosen = st.text_input("Nama Dosen")
        k4, k5, k6 = st.columns(3)
        hari = k4.selectbox("Hari yang diinginkan", hari_kuliah(data))
        mulai = k5.time_input("Jam Mulai", value=time(8, 0))
        selesai = k6.time_input("Jam Selesai", value=time(10, 30))
        ruang = st.text_input("Ruangan (opsional)")

        if st.form_submit_button("Tambah Mata Kuliah", type="primary"):
            galat = _tambah_mata_kuliah(data, {
                "mahasiswa": mahasiswa, "nama": nama, "kode": kode,
                "sks": sks, "dosen": dosen, "kelas": kelas, "hari": hari,
                "mulai": mulai.strftime("%H:%M"),
                "selesai": selesai.strftime("%H:%M"), "ruang": ruang,
            })
            if galat:
                st.error(galat)
            elif _simpan(data):
                st.rerun()

    st.caption(
        "Jika mata kuliah dan kelasnya sudah ada, hari dan jamnya "
        "mengikuti data yang pertama diinput."
    )

    with st.expander("Impor banyak data dari CSV"):
        berkas = st.file_uploader("File CSV", type=["csv"], key="csv_kuliah")
        if berkas and st.button("Impor CSV", type="primary"):
            try:
                baris = pd.read_csv(berkas, dtype=str).fillna("").to_dict("records")
            except (ValueError, UnicodeError) as error:
                st.error(f"File tidak bisa dibaca: {error}")
            else:
                galat = [g for g in (_tambah_mata_kuliah(data, b) for b in baris) if g]
                st.session_state["pesan_impor"] = (
                    f"{len(baris) - len(galat)} baris masuk, {len(galat)} dilewati. "
                    + " ".join(galat[:3]))
                _simpan(data)
                st.rerun()
    if "pesan_impor" in st.session_state:
        st.success(st.session_state.pop("pesan_impor"))

    st.divider()
    st.subheader("Daftar Mata Kuliah")

    if not data["mata_kuliah"]:
        st.info("Belum ada mata kuliah. Tambahkan melalui formulir di atas.")
        return

    if not all(lengkap(m) for m in data["mata_kuliah"]):
        st.warning(
            "Ada data lama tanpa nama mahasiswa atau jam. Data itu tidak "
            "dijadwalkan; hapus lalu input ulang."
        )

    tabel = pd.DataFrame(
        [{k: m.get(k, "") for k in KOLOM_CSV} for m in data["mata_kuliah"]])
    st.dataframe(tabel, use_container_width=True, hide_index=True)
    st.download_button(
        "Unduh CSV", tabel.to_csv(index=False), "mata_kuliah.csv", "text/csv")

    pilihan = {
        f"{m.get('mahasiswa', '-')} · {m.get('nama', '')} · {m['id'][:8]}": m["id"]
        for m in data["mata_kuliah"]
    }
    label = st.selectbox("Pilih mata kuliah untuk dihapus", list(pilihan))
    kiri, kanan = st.columns(2)

    if kiri.button("Hapus Mata Kuliah"):
        data["mata_kuliah"] = [
            m for m in data["mata_kuliah"] if m.get("id") != pilihan[label]]
        if _simpan(data):
            st.rerun()

    yakin = kanan.checkbox("Saya yakin ingin menghapus semua mata kuliah")
    if kanan.button("Hapus Semua", disabled=not yakin):
        data["mata_kuliah"] = []
        if _simpan(data):
            st.rerun()


def _form_pengaturan(data):
    atur = pengaturan(data)
    with st.form("form_pengaturan"):
        st.markdown("**Pengaturan Kuliah**")
        k1, k2, k3 = st.columns(3)
        awal = k1.selectbox("Dari hari", HARI, index=HARI.index(atur["hari_awal"]))
        akhir = k2.selectbox("Sampai hari", HARI, index=HARI.index(atur["hari_akhir"]))
        maks = k3.number_input(
            "Maksimal SKS per hari", min_value=1, max_value=24, value=atur["maks_sks"])
        k4, k5 = st.columns(2)
        jam_awal = k4.time_input("Kuliah paling pagi", time.fromisoformat(atur["jam_awal"]))
        jam_akhir = k5.time_input("Kuliah paling sore", time.fromisoformat(atur["jam_akhir"]))
        minimal = st.checkbox(
            "Minimalkan jumlah hari kuliah", value=atur["minimal"],
            help="Dicentang: hari diisi sepadat mungkin. Tidak: hari yang diminta didahulukan.")

        if st.form_submit_button("Simpan & Susun Jadwal", type="primary"):
            if HARI.index(awal) > HARI.index(akhir):
                st.error("'Dari hari' tidak boleh setelah 'Sampai hari'.")
            elif jam_awal >= jam_akhir:
                st.error("Jam paling sore harus setelah jam paling pagi.")
            else:
                data["pengaturan"] = {
                    "hari_awal": awal, "hari_akhir": akhir, "maks_sks": int(maks),
                    "jam_awal": jam_awal.strftime("%H:%M"),
                    "jam_akhir": jam_akhir.strftime("%H:%M"), "minimal": minimal,
                }
                if _simpan(data):
                    st.rerun()


def _halaman_jadwal(data):
    _form_pengaturan(data)
    st.divider()
    st.subheader("Jadwal Otomatis")

    hasil = susun(data)
    if not hasil["kelas"]:
        st.info("Belum ada data. Isi dulu di bagian Mata Kuliah.")
        return

    dipakai = hasil["hari_dipakai"]
    st.info(
        f"Hari kuliah yang dipakai: {len(dipakai)} ({', '.join(dipakai) or '-'}). "
        f"Batas bawah teoretis: {hasil['batas_bawah']} hari.")
    ditolak = sum(k["hari"] is None for k in hasil["kelas"])
    if ditolak:
        st.warning(f"{ditolak} kelas tidak mendapat jadwal. Longgarkan pengaturan.")

    siapa = st.selectbox(
        "Tampilkan jadwal", ["Semua mahasiswa"] + daftar_mahasiswa(data),
        key="filter_jadwal")
    kelas = [
        k for k in hasil["kelas"]
        if siapa == "Semua mahasiswa"
        or siapa.casefold() in {m.casefold() for m in k["mahasiswa"]}
    ]
    kelas.sort(key=lambda k: (HARI.index(k["hari"]) if k["hari"] else 7, k["mulai"]))
    tabel = pd.DataFrame([
        {
            "Status": status(k),
            "Hari": k["hari"] or "-",
            "Mulai": k["mulai"] if k["hari"] else "-",
            "Selesai": k["selesai"] if k["hari"] else "-",
            "Mata Kuliah": k["nama"],
            "Kelas": k["kelas"],
            "SKS": k["sks"],
            "Dosen": k["dosen"],
            "Mahasiswa": ", ".join(k["mahasiswa"]),
            "Keterangan": k["alasan"],
        }
        for k in kelas
    ])
    st.dataframe(tabel, use_container_width=True, hide_index=True)
    st.download_button(
        "Unduh Jadwal (CSV)", tabel.to_csv(index=False), "jadwal.csv", "text/csv")


def _halaman_tugas(data):

    daftar_mk = ["Umum"] + sorted(
        {item["nama"] for item in data["mata_kuliah"] if item.get("nama")})

    with st.form("form_tugas", clear_on_submit=True):
        nama = st.text_input("Nama Tugas")
        mata_kuliah = st.selectbox("Mata Kuliah", daftar_mk)

        tenggat = st.date_input(
            "Deadline",
            value=date.today() + timedelta(days=7),
        )

        prioritas = st.selectbox(
            "Prioritas",
            ["Rendah", "Sedang", "Tinggi"],
            index=1,
        )

        catatan = st.text_area("Catatan (opsional)")
        tambah = st.form_submit_button(
            "Tambah Tugas",
            type="primary",
        )

        if tambah:
            if not nama.strip():
                st.error("Nama tugas wajib diisi.")
            else:
                data["tugas"].append({
                    "id": _buat_id(),
                    "nama": nama.strip(),
                    "mata_kuliah": mata_kuliah,
                    "tenggat": _format_tanggal(tenggat),
                    "prioritas": prioritas,
                    "status": "Belum selesai",
                    "catatan": catatan.strip(),
                })

                if _simpan(data):
                    st.rerun()

    st.divider()
    st.subheader("Daftar Tugas")

    if not data["tugas"]:
        st.info("Belum ada tugas yang dicatat.")
        return

    for item in sorted(
        data["tugas"],
        key=lambda tugas: tugas.get("tenggat", ""),
    ):
        with st.container(border=True):
            kiri, kanan = st.columns([3, 1])

            with kiri:
                st.markdown(f"**{item.get('nama', 'Tugas')}**")
                st.caption(
                    f"{item.get('mata_kuliah', 'Umum')} · "
                    f"Deadline: {item.get('tenggat', '-')}"
                )
                st.write(
                    f"Prioritas: {item.get('prioritas', 'Sedang')}"
                )

                if item.get("catatan"):
                    st.caption(item["catatan"])

            with kanan:
                st.write(item.get("status", "Belum selesai"))

                if item.get("status") != "Selesai":
                    if st.button(
                        "Tandai Selesai",
                        key=f"selesai_{item['id']}",
                    ):
                        for tugas in data["tugas"]:
                            if tugas.get("id") == item["id"]:
                                tugas["status"] = "Selesai"

                        if _simpan(data):
                            st.rerun()
                else:
                    if st.button(
                        "Batalkan",
                        key=f"batal_{item['id']}",
                    ):
                        for tugas in data["tugas"]:
                            if tugas.get("id") == item["id"]:
                                tugas["status"] = "Belum selesai"

                        if _simpan(data):
                            st.rerun()

    pilihan = {
        f"{item.get('nama', 'Tugas')} · {item['id'][:8]}": item["id"]
        for item in data["tugas"]
    }

    label = st.selectbox(
        "Pilih tugas untuk dihapus",
        options=list(pilihan.keys()),
        key="pilih_hapus_tugas",
    )

    if st.button("Hapus Tugas"):
        id_pilihan = pilihan[label]

        data["tugas"] = [
            item for item in data["tugas"]
            if item.get("id") != id_pilihan
        ]

        if _simpan(data):
            st.rerun()


def _halaman_kelola(data):
    st.title("Kelola Kuliah")
    halaman = {
        "Mata Kuliah": _halaman_mata_kuliah,
        "Jadwal Kuliah": _halaman_jadwal,
        "Tugas & Deadline": _halaman_tugas,
    }
    bagian = st.radio(
        "Bagian", list(halaman), horizontal=True,
        key="bagian_kelola", label_visibility="collapsed",
    )
    halaman[bagian](data)


def render_academic_planner(menu):
    """Menampilkan halaman akademik sesuai menu yang dipilih."""
    if not sinkronkan_data(_salin_data):
        return

    data = _salin_data(st.session_state["academic_data"])

    if menu == "Dashboard Akademik":
        dashboard(data)
    elif menu == "Kelola Kuliah":
        _halaman_kelola(data)
    elif menu == "Kalender":
        st.markdown(GAYA, unsafe_allow_html=True)
        kalender(data)
