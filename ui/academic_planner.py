from datetime import date, datetime, time, timedelta
from uuid import uuid4

import pandas as pd
import streamlit as st

from ui.dashboard import GAYA, dashboard, kalender
from ui.jadwal_greedy import hari_kuliah, pengaturan, status, susun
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


def _halaman_mata_kuliah(data):

    with st.form("form_mata_kuliah", clear_on_submit=True):
        nama = st.text_input("Nama Mata Kuliah")
        kode = st.text_input("Kode Mata Kuliah")
        sks = st.number_input(
            "Jumlah SKS",
            min_value=1,
            max_value=6,
            value=3,
        )
        dosen = st.text_input("Nama Dosen")
        kelas = st.text_input("Kelas")

        tambah = st.form_submit_button(
            "Tambah Mata Kuliah",
            type="primary",
        )

        if tambah:
            if not nama.strip():
                st.error("Nama mata kuliah wajib diisi.")
            elif any(
                item.get("nama", "").casefold() == nama.strip().casefold()
                for item in data["mata_kuliah"]
            ):
                st.error("Mata kuliah tersebut sudah terdaftar.")
            else:
                data["mata_kuliah"].append({
                    "id": _buat_id(),
                    "nama": nama.strip(),
                    "kode": kode.strip(),
                    "sks": int(sks),
                    "dosen": dosen.strip(),
                    "kelas": kelas.strip(),
                })

                if _simpan(data):
                    st.rerun()

    st.divider()
    st.subheader("Daftar Mata Kuliah")

    if not data["mata_kuliah"]:
        st.info("Belum ada mata kuliah. Tambahkan melalui formulir di atas.")
        return

    tabel = pd.DataFrame([
        {
            "Nama": item.get("nama", ""),
            "Kode": item.get("kode", ""),
            "SKS": item.get("sks", 0),
            "Dosen": item.get("dosen", ""),
            "Kelas": item.get("kelas", ""),
        }
        for item in data["mata_kuliah"]
    ])

    st.dataframe(tabel, use_container_width=True, hide_index=True)

    pilihan = {
        (
            f"{item.get('nama', '')} "
            f"({item.get('kode') or '-'}) · {item['id'][:8]}"
        ): item["id"]
        for item in data["mata_kuliah"]
    }

    label = st.selectbox(
        "Pilih mata kuliah untuk dihapus",
        options=list(pilihan.keys()),
    )

    if st.button("Hapus Mata Kuliah", type="secondary"):
        id_pilihan = pilihan[label]

        sedang_digunakan = any(
            item.get("mata_kuliah") in [
                mk.get("nama")
                for mk in data["mata_kuliah"]
                if mk.get("id") == id_pilihan
            ]
            for item in data["jadwal"] + data["tugas"]
        )

        if sedang_digunakan:
            st.warning(
                "Mata kuliah ini masih digunakan oleh jadwal atau tugas. "
                "Hapus atau ubah data terkait terlebih dahulu."
            )
        else:
            data["mata_kuliah"] = [
                item for item in data["mata_kuliah"]
                if item.get("id") != id_pilihan
            ]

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
            "Maksimal SKS per hari", min_value=1, max_value=24, value=atur["maks_sks"]
        )
        if st.form_submit_button("Simpan Pengaturan"):
            if HARI.index(awal) > HARI.index(akhir):
                st.error("'Dari hari' tidak boleh setelah 'Sampai hari'.")
            else:
                data["pengaturan"] = {
                    "hari_awal": awal, "hari_akhir": akhir, "maks_sks": int(maks),
                }
                if _simpan(data):
                    st.rerun()


def _halaman_jadwal(data):
    _form_pengaturan(data)

    daftar_mk = [
        item.get("nama", "")
        for item in data["mata_kuliah"]
        if item.get("nama")
    ]

    if not daftar_mk:
        st.warning("Tambahkan mata kuliah terlebih dahulu.")
        return

    with st.form("form_jadwal", clear_on_submit=True):
        mata_kuliah = st.selectbox("Mata Kuliah", daftar_mk)
        hari = st.selectbox("Hari yang diinginkan", hari_kuliah(data))

        kolom_waktu = st.columns(2)

        with kolom_waktu[0]:
            mulai = st.time_input(
                "Jam Mulai",
                value=time(8, 0),
                key="jadwal_mulai",
            )

        with kolom_waktu[1]:
            selesai = st.time_input(
                "Jam Selesai",
                value=time(10, 0),
                key="jadwal_selesai",
            )

        ruang = st.text_input("Ruangan (opsional, tidak dibatasi)")
        tambah = st.form_submit_button(
            "Tambah Jadwal",
            type="primary",
        )

        if tambah:
            if selesai <= mulai:
                st.error("Jam selesai harus setelah jam mulai.")
            else:
                data["jadwal"].append({
                    "id": _buat_id(),
                    "mata_kuliah": mata_kuliah,
                    "hari": hari,
                    "mulai": mulai.strftime("%H:%M"),
                    "selesai": selesai.strftime("%H:%M"),
                    "ruang": ruang.strip(),
                })

                if _simpan(data):
                    st.rerun()

    st.divider()
    st.subheader("Daftar Jadwal")

    if not data["jadwal"]:
        st.info("Belum ada jadwal kuliah.")
        return

    penempatan = sorted(
        susun(data),
        key=lambda b: (
            HARI.index(b["hari"]) if b["hari"] else 7,
            b["item"].get("mulai", ""),
        ),
    )
    dipindah = sum(status(b) == "↪ Dipindah" for b in penempatan)
    ditolak = sum(b["hari"] is None for b in penempatan)
    if dipindah:
        st.info(f"{dipindah} kuliah dipindah ke hari lain.")
    if ditolak:
        st.warning(f"{ditolak} kuliah ditolak karena tidak ada hari yang cukup.")

    st.dataframe(
        pd.DataFrame([
            {
                "Status": status(b),
                "Hari Diminta": b["item"].get("hari", ""),
                "Hari Jadi": b["hari"] or "-",
                "Mata Kuliah": b["item"].get("mata_kuliah", ""),
                "SKS": b["sks"],
                "Mulai": b["item"].get("mulai", ""),
                "Selesai": b["item"].get("selesai", ""),
                "Ruang": b["item"].get("ruang", ""),
                "Alasan": b["alasan"],
            }
            for b in penempatan
        ]),
        use_container_width=True,
        hide_index=True,
    )

    pilihan = {
        (
            f"{item.get('hari')} · {item.get('mulai')} · "
            f"{item.get('mata_kuliah')} · {item['id'][:8]}"
        ): item["id"]
        for item in data["jadwal"]
    }

    label = st.selectbox(
        "Pilih jadwal untuk dihapus",
        options=list(pilihan.keys()),
    )

    if st.button("Hapus Jadwal"):
        id_pilihan = pilihan[label]

        data["jadwal"] = [
            item for item in data["jadwal"]
            if item.get("id") != id_pilihan
        ]

        if _simpan(data):
            st.rerun()


def _halaman_tugas(data):

    daftar_mk = ["Umum"] + [
        item.get("nama", "")
        for item in data["mata_kuliah"]
        if item.get("nama")
    ]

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
