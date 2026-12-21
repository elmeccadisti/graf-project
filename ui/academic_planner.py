
from datetime import date, datetime, time, timedelta
from uuid import uuid4

import pandas as pd
import streamlit as st

from ui.browser_storage import baca_data, simpan_data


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

    for kunci in hasil:
        nilai = data.get(kunci, [])

        if isinstance(nilai, list):
            hasil[kunci] = [
                dict(item)
                for item in nilai
                if isinstance(item, dict)
            ]

    return hasil


def _simpan(data):
    """Menyimpan data ke Local Storage dan memperbarui cache sesi."""
    data_valid = _salin_data(data)

    try:
        berhasil = simpan_data(data_valid)
    except Exception as error:
        st.error(f"Gagal menyimpan data: {error}")
        return False

    if berhasil:
        st.session_state["academic_data"] = data_valid
        st.success("Perubahan berhasil dikirim ke penyimpanan browser.")
        return True

    st.error("Data gagal dikirim ke penyimpanan browser.")
    return False


def _format_tanggal(nilai):
    if isinstance(nilai, date):
        return nilai.isoformat()
    return str(nilai)


def _ambil_data():
    if "academic_data" not in st.session_state:
        st.session_state["academic_data"] = None

    return st.session_state["academic_data"]


def _muat_data_browser():
    """Memuat data dari Local Storage browser."""
    try:
        data = baca_data()

        if data is None:
            st.session_state["academic_data"] = _salin_data({})
            st.info(
                "Belum ada data tersimpan. Kamu bisa mulai menambahkan "
                "mata kuliah, jadwal, dan tugas."
            )
        else:
            st.session_state["academic_data"] = _salin_data(data)
            st.success("Data dari browser berhasil dimuat.")

    except Exception as error:
        st.error(f"Gagal membaca data browser: {error}")


def _pastikan_data():
    data = _ambil_data()

    if data is None:
        st.warning(
            "Muat data browser terlebih dahulu agar data lama tidak "
            "tertimpa."
        )

        if st.button("Muat Data dari Browser", type="primary"):
            _muat_data_browser()
            st.rerun()

        return None

    return _salin_data(data)


def _judul_halaman(judul, deskripsi):
    st.title(judul)
    st.caption(deskripsi)


def _buat_id():
    return str(uuid4())


def _dashboard(data):
    _judul_halaman(
        "Dashboard Akademik",
        "Ringkasan kegiatan kuliah dan tugasmu.",
    )

    hari_ini = date.today()
    nama_hari = HARI[hari_ini.weekday()]

    jadwal_hari_ini = [
        item for item in data["jadwal"]
        if item.get("hari") == nama_hari
    ]
    jadwal_hari_ini.sort(key=lambda item: item.get("mulai", ""))

    tugas_belum = [
        item for item in data["tugas"]
        if item.get("status") != "Selesai"
    ]

    tugas_terdekat = []

    for item in tugas_belum:
        try:
            tenggat = date.fromisoformat(item["tenggat"])
            if tenggat >= hari_ini:
                tugas_terdekat.append((tenggat, item))
        except (KeyError, TypeError, ValueError):
            continue

    tugas_terdekat.sort(key=lambda pasangan: pasangan[0])

    selesai = sum(
        1 for item in data["tugas"]
        if item.get("status") == "Selesai"
    )

    total_tugas = len(data["tugas"])
    belum_selesai = total_tugas - selesai

    kolom = st.columns(4)
    kolom[0].metric("Mata Kuliah", len(data["mata_kuliah"]))
    kolom[1].metric("Jadwal Kuliah", len(data["jadwal"]))
    kolom[2].metric("Tugas Belum Selesai", belum_selesai)
    kolom[3].metric("Tugas Selesai", selesai)

    st.divider()

    kiri, kanan = st.columns([1.15, 1])

    with kiri:
        st.subheader(f"Jadwal Hari Ini · {nama_hari}")

        if not jadwal_hari_ini:
            st.info("Tidak ada jadwal kuliah hari ini.")
        else:
            for item in jadwal_hari_ini:
                with st.container(border=True):
                    st.markdown(
                        f"**{item.get('mata_kuliah', 'Kuliah')}**"
                    )
                    st.write(
                        f"{item.get('mulai', '--:--')} – "
                        f"{item.get('selesai', '--:--')}"
                    )
                    st.caption(f"Ruang: {item.get('ruang') or '-'}")

    with kanan:
        st.subheader("Deadline Terdekat")

        if not tugas_terdekat:
            st.info("Tidak ada deadline yang akan datang.")
        else:
            for tenggat, item in tugas_terdekat[:5]:
                with st.container(border=True):
                    st.markdown(f"**{item.get('nama', 'Tugas')}**")
                    st.caption(
                        f"{item.get('mata_kuliah', '-')} · "
                        f"{tenggat.strftime('%d %B %Y')}"
                    )
                    st.write(
                        f"Prioritas: {item.get('prioritas', 'Sedang')}"
                    )

    if total_tugas:
        st.divider()
        st.subheader("Progres Tugas")

        progres = selesai / total_tugas
        st.progress(progres)
        st.caption(
            f"{selesai} dari {total_tugas} tugas selesai "
            f"({progres:.0%})."
        )


def _halaman_mata_kuliah(data):
    _judul_halaman(
        "Mata Kuliah",
        "Kelola daftar mata kuliah yang sedang kamu ambil.",
    )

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


def _halaman_jadwal(data):
    _judul_halaman(
        "Jadwal Kuliah",
        "Atur waktu perkuliahan setiap minggu.",
    )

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
        hari = st.selectbox("Hari", HARI)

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

        ruang = st.text_input("Ruangan")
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

    urutan_hari = {
        nama: indeks for indeks, nama in enumerate(HARI)
    }

    jadwal_urut = sorted(
        data["jadwal"],
        key=lambda item: (
            urutan_hari.get(item.get("hari"), 7),
            item.get("mulai", ""),
        ),
    )

    tabel = pd.DataFrame([
        {
            "Hari": item.get("hari", ""),
            "Mata Kuliah": item.get("mata_kuliah", ""),
            "Mulai": item.get("mulai", ""),
            "Selesai": item.get("selesai", ""),
            "Ruang": item.get("ruang", ""),
        }
        for item in jadwal_urut
    ])

    st.dataframe(tabel, use_container_width=True, hide_index=True)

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
    _judul_halaman(
        "Tugas & Deadline",
        "Catat tugas, tentukan prioritas, dan pantau progres pengerjaan.",
    )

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


def _halaman_kalender(data):
    _judul_halaman(
        "Kalender Akademik",
        "Lihat jadwal kuliah dan deadline tugas dalam satu minggu.",
    )

    tanggal_pilihan = st.date_input(
        "Pilih tanggal dalam minggu",
        value=date.today(),
    )

    awal_minggu = tanggal_pilihan - timedelta(
        days=tanggal_pilihan.weekday()
    )

    for indeks, nama_hari in enumerate(HARI):
        tanggal = awal_minggu + timedelta(days=indeks)

        jadwal_hari = [
            item for item in data["jadwal"]
            if item.get("hari") == nama_hari
        ]

        jadwal_hari.sort(key=lambda item: item.get("mulai", ""))

        tugas_hari = [
            item for item in data["tugas"]
            if item.get("tenggat") == tanggal.isoformat()
        ]

        with st.expander(
            f"{nama_hari}, {tanggal.strftime('%d %B %Y')}",
            expanded=(tanggal == date.today()),
        ):
            if not jadwal_hari and not tugas_hari:
                st.caption("Tidak ada agenda.")
                continue

            for item in jadwal_hari:
                st.write(
                    f"**{item.get('mulai')}–{item.get('selesai')}** · "
                    f"{item.get('mata_kuliah')} "
                    f"(Ruang {item.get('ruang') or '-'})"
                )

            for item in tugas_hari:
                st.write(
                    f"📝 **Deadline:** {item.get('nama')} "
                    f"({item.get('status', 'Belum selesai')})"
                )


def render_academic_planner():
    """Menampilkan aplikasi Academic Planner mahasiswa."""

    st.sidebar.title("Schedulify")
    st.sidebar.caption("Academic Planner")

    if st.sidebar.button(
        "Muat Ulang Data Browser",
        use_container_width=True,
    ):
        _muat_data_browser()
        st.rerun()

    menu = st.sidebar.radio(
        "Navigasi Planner",
        [
            "Dashboard",
            "Mata Kuliah",
            "Jadwal Kuliah",
            "Tugas & Deadline",
            "Kalender",
        ],
        key="navigasi_academic_planner",
    )

    data = _pastikan_data()

    if data is None:
        return

    if menu == "Dashboard":
        _dashboard(data)
    elif menu == "Mata Kuliah":
        _halaman_mata_kuliah(data)
    elif menu == "Jadwal Kuliah":
        _halaman_jadwal(data)
    elif menu == "Tugas & Deadline":
        _halaman_tugas(data)
    elif menu == "Kalender":
        _halaman_kalender(data)
