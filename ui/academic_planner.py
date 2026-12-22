
import csv
import io
import uuid
from datetime import time

import streamlit as st


# ============================================================
# 1. UTILITAS DATA
# ============================================================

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
    """Menyalin data akademik sekaligus mempertahankan kegiatan terpadu."""
    hasil = {
        "mata_kuliah": [],
        "jadwal": [],
        "tugas": [],
        "activities": [],
    }

    if not isinstance(data, dict):
        return hasil

    if isinstance(data.get("pengaturan"), dict):
        hasil["pengaturan"] = dict(data["pengaturan"])

    for kunci in (
        "mata_kuliah",
        "jadwal",
        "tugas",
        "activities",
    ):
        nilai = data.get(kunci, [])

        if isinstance(nilai, list):
            hasil[kunci] = [
                dict(item)
                for item in nilai
                if isinstance(item, dict)
            ]

    return hasil


def _buat_id():
    return str(uuid.uuid4())


def _simpan_perubahan(data):
    """
    Memperbarui data akademik pada session state.

    Data lain seperti tugas dan activities tetap dipertahankan.
    """
    st.session_state["academic_data"] = _salin_data(data)


def _format_jam(nilai):
    if isinstance(nilai, time):
        return nilai.strftime("%H:%M")

    return str(nilai)


def _ambil_mata_kuliah(data, mata_kuliah_id):
    for mk in data.get("mata_kuliah", []):
        if mk.get("id") == mata_kuliah_id:
            return mk

    return None


def _label_mata_kuliah(mk):
    kode = mk.get("kode", "-")
    nama = mk.get("nama", "Tanpa nama")

    return f"{kode} - {nama}"


# ============================================================
# 2. VALIDASI JADWAL
# ============================================================

def _cek_bentrok(
    data,
    hari,
    jam_mulai,
    jam_selesai,
    exclude_id=None,
):
    """
    Memeriksa apakah jadwal baru bertabrakan
    dengan jadwal kuliah yang sudah ada.
    """

    mulai = _format_jam(jam_mulai)
    selesai = _format_jam(jam_selesai)

    if mulai >= selesai:
        return "Jam selesai harus lebih besar dari jam mulai."

    for jadwal in data.get("jadwal", []):

        if jadwal.get("id") == exclude_id:
            continue

        if jadwal.get("hari") != hari:
            continue

        mulai_lama = jadwal.get("jam_mulai", "00:00")
        selesai_lama = jadwal.get("jam_selesai", "00:00")

        # Dua interval bertabrakan jika:
        # mulai baru < selesai lama
        # dan selesai baru > mulai lama.
        if mulai < selesai_lama and selesai > mulai_lama:

            mk = _ambil_mata_kuliah(
                data,
                jadwal.get("mata_kuliah_id"),
            )

            nama = (
                mk.get("nama", "Mata kuliah lain")
                if mk
                else "Jadwal lain"
            )

            return (
                f"Bentrok dengan {nama} "
                f"({mulai_lama}–{selesai_lama})."
            )

    return None


# ============================================================
# 3. MANAJEMEN MATA KULIAH
# ============================================================

def _render_mata_kuliah(data):

    st.markdown("### 📚 Daftar Mata Kuliah")

    daftar = data["mata_kuliah"]

    with st.expander("➕ Tambahkan Mata Kuliah", expanded=False):

        with st.form("form_tambah_mata_kuliah"):

            kode = st.text_input(
                "Kode Mata Kuliah",
                placeholder="Contoh: SD231101",
            )

            nama = st.text_input(
                "Nama Mata Kuliah",
                placeholder="Contoh: Matematika Diskrit",
            )

            kolom1, kolom2 = st.columns(2)

            with kolom1:
                sks = st.number_input(
                    "Jumlah SKS",
                    min_value=1,
                    max_value=6,
                    value=3,
                    step=1,
                )

            with kolom2:
                dosen = st.text_input(
                    "Nama Dosen",
                    placeholder="Nama dosen pengampu",
                )

            submitted = st.form_submit_button(
                "Simpan Mata Kuliah",
                type="primary",
                use_container_width=True,
            )

            if submitted:

                if not kode.strip() or not nama.strip():
                    st.error("Kode dan nama mata kuliah wajib diisi.")

                elif any(
                    mk.get("kode", "").lower() == kode.strip().lower()
                    for mk in daftar
                ):
                    st.error("Kode mata kuliah sudah digunakan.")

                else:
                    daftar.append({
                        "id": _buat_id(),
                        "kode": kode.strip(),
                        "nama": nama.strip(),
                        "sks": int(sks),
                        "dosen": dosen.strip(),
                    })

                    _simpan_perubahan(data)

                    st.success("Mata kuliah berhasil ditambahkan.")
                    st.rerun()

    if not daftar:
        st.info("Belum ada mata kuliah. Silakan tambahkan terlebih dahulu.")
        return

    for mk in daftar:

        with st.container(border=True):

            kolom1, kolom2 = st.columns([4, 1])

            with kolom1:
                st.markdown(f"**{_label_mata_kuliah(mk)}**")
                st.caption(
                    f"{mk.get('sks', 0)} SKS"
                    f" · Dosen: {mk.get('dosen') or '-'}"
                )

            with kolom2:
                if st.button(
                    "🗑️",
                    key=f"hapus_mk_{mk.get('id')}",
                    help="Hapus mata kuliah",
                ):
                    mk_id = mk.get("id")

                    data["mata_kuliah"] = [
                        item
                        for item in data["mata_kuliah"]
                        if item.get("id") != mk_id
                    ]

                    # Hapus jadwal yang terkait.
                    data["jadwal"] = [
                        item
                        for item in data["jadwal"]
                        if item.get("mata_kuliah_id") != mk_id
                    ]

                    _simpan_perubahan(data)
                    st.rerun()


# ============================================================
# 4. EDIT MATA KULIAH
# ============================================================

def _render_edit_mata_kuliah(data):

    daftar = data["mata_kuliah"]

    if not daftar:
        return

    with st.expander("✏️ Edit Mata Kuliah"):

        pilihan = st.selectbox(
            "Pilih Mata Kuliah",
            daftar,
            format_func=_label_mata_kuliah,
            key="pilih_edit_mk",
        )

        if pilihan is None:
            return

        with st.form("form_edit_mata_kuliah"):

            kode = st.text_input(
                "Kode",
                value=pilihan.get("kode", ""),
            )

            nama = st.text_input(
                "Nama Mata Kuliah",
                value=pilihan.get("nama", ""),
            )

            sks = st.number_input(
                "SKS",
                min_value=1,
                max_value=6,
                value=max(1, min(6, int(pilihan.get("sks", 3)))),
            )

            dosen = st.text_input(
                "Dosen",
                value=pilihan.get("dosen", ""),
            )

            submitted = st.form_submit_button(
                "Simpan Perubahan",
                type="primary",
                use_container_width=True,
            )

            if submitted:

                kode_duplikat = any(
                    mk.get("id") != pilihan.get("id")
                    and mk.get("kode", "").lower() == kode.strip().lower()
                    for mk in daftar
                )

                if not kode.strip() or not nama.strip():
                    st.error("Kode dan nama tidak boleh kosong.")

                elif kode_duplikat:
                    st.error("Kode mata kuliah sudah digunakan.")

                else:
                    pilihan.update({
                        "kode": kode.strip(),
                        "nama": nama.strip(),
                        "sks": int(sks),
                        "dosen": dosen.strip(),
                    })

                    _simpan_perubahan(data)
                    st.success("Mata kuliah berhasil diperbarui.")
                    st.rerun()


# ============================================================
# 5. IMPOR MATA KULIAH CSV
# ============================================================

def _render_import_csv(data):

    with st.expander("📥 Impor Mata Kuliah dari CSV"):

        st.caption(
            "CSV harus memiliki kolom kode, nama, sks, dan dosen. "
            "Kolom dosen boleh dikosongkan."
        )

        template = (
            "kode,nama,sks,dosen\n"
            "SD231101,Matematika Diskrit,3,Nama Dosen\n"
            "SD231102,Struktur Data,3,Nama Dosen\n"
        )

        st.download_button(
            "⬇️ Unduh Template CSV",
            data=template,
            file_name="template_mata_kuliah.csv",
            mime="text/csv",
        )

        file = st.file_uploader(
            "Pilih File CSV",
            type=["csv"],
            key="upload_mata_kuliah",
        )

        if file is not None:

            try:
                isi = file.getvalue().decode("utf-8-sig")

                pembaca = csv.DictReader(io.StringIO(isi))

                kolom_wajib = {"kode", "nama", "sks"}

                if not kolom_wajib.issubset(
                    set(pembaca.fieldnames or [])
                ):
                    st.error(
                        "CSV harus memiliki kolom: kode, nama, sks."
                    )
                    return

                baris = list(pembaca)

                st.write(f"Jumlah baris ditemukan: **{len(baris)}**")

                if st.button(
                    "Impor Mata Kuliah",
                    type="primary",
                    key="tombol_import_csv",
                ):

                    kode_tersedia = {
                        mk.get("kode", "").strip().lower()
                        for mk in data["mata_kuliah"]
                    }

                    berhasil = 0
                    dilewati = 0

                    for baris_data in baris:

                        kode = (baris_data.get("kode") or "").strip()
                        nama = (baris_data.get("nama") or "").strip()

                        if not kode or not nama:
                            dilewati += 1
                            continue

                        if kode.lower() in kode_tersedia:
                            dilewati += 1
                            continue

                        try:
                            sks = int(baris_data.get("sks", 3))

                            if not 1 <= sks <= 6:
                                raise ValueError

                        except (ValueError, TypeError):
                            dilewati += 1
                            continue

                        data["mata_kuliah"].append({
                            "id": _buat_id(),
                            "kode": kode,
                            "nama": nama,
                            "sks": sks,
                            "dosen": (
                                baris_data.get("dosen") or ""
                            ).strip(),
                        })

                        kode_tersedia.add(kode.lower())
                        berhasil += 1

                    _simpan_perubahan(data)

                    st.success(
                        f"Berhasil mengimpor {berhasil} mata kuliah."
                    )

                    if dilewati:
                        st.warning(
                            f"{dilewati} baris dilewati karena "
                            "duplikat atau data tidak valid."
                        )

                    st.rerun()

            except (UnicodeDecodeError, csv.Error):
                st.error(
                    "File CSV tidak dapat dibaca. "
                    "Pastikan format file benar."
                )


# ============================================================
# 6. MANAJEMEN JADWAL KULIAH
# ============================================================

def _render_jadwal(data):

    st.markdown("### 🗓️ Jadwal Kuliah")

    daftar_mk = data["mata_kuliah"]
    daftar_jadwal = data["jadwal"]

    if not daftar_mk:
        st.info(
            "Tambahkan mata kuliah terlebih dahulu "
            "sebelum membuat jadwal."
        )
        return

    pilihan_mk = {
        _label_mata_kuliah(mk): mk
        for mk in daftar_mk
    }

    with st.expander("➕ Tambahkan Jadwal Kuliah", expanded=False):

        with st.form("form_tambah_jadwal"):

            nama_mk = st.selectbox(
                "Mata Kuliah",
                list(pilihan_mk.keys()),
            )

            kolom1, kolom2 = st.columns(2)

            with kolom1:
                hari = st.selectbox(
                    "Hari",
                    HARI,
                )

                jam_mulai = st.time_input(
                    "Jam Mulai",
                    value=time(7, 0),
                    step=300,
                )

            with kolom2:
                ruangan = st.text_input(
                    "Ruangan",
                    placeholder="Contoh: C-101",
                )

                jam_selesai = st.time_input(
                    "Jam Selesai",
                    value=time(9, 0),
                    step=300,
                )

            submitted = st.form_submit_button(
                "Simpan Jadwal",
                type="primary",
                use_container_width=True,
            )

            if submitted:

                mk = pilihan_mk[nama_mk]

                if jam_mulai >= jam_selesai:
                    st.error(
                        "Jam selesai harus lebih besar dari jam mulai."
                    )

                else:
                    bentrok = _cek_bentrok(
                        data,
                        hari,
                        jam_mulai,
                        jam_selesai,
                    )

                    if bentrok:
                        st.error(
                            f"Jadwal tidak dapat disimpan: {bentrok}"
                        )

                    else:
                        data["jadwal"].append({
                            "id": _buat_id(),
                            "mata_kuliah_id": mk["id"],
                            "mata_kuliah": mk["nama"],
                            "hari": hari,
                            "jam_mulai": _format_jam(jam_mulai),
                            "jam_selesai": _format_jam(jam_selesai),
                            "ruangan": ruangan.strip(),
                        })

                        _simpan_perubahan(data)

                        st.success("Jadwal berhasil ditambahkan.")
                        st.rerun()

    if not daftar_jadwal:
        st.info("Belum ada jadwal kuliah.")
        return

    urutan_hari = {
        nama: indeks
        for indeks, nama in enumerate(HARI)
    }

    jadwal_urut = sorted(
        daftar_jadwal,
        key=lambda item: (
            urutan_hari.get(item.get("hari"), 99),
            item.get("jam_mulai", "00:00"),
        ),
    )

    for jadwal in jadwal_urut:

        mk = _ambil_mata_kuliah(
            data,
            jadwal.get("mata_kuliah_id"),
        )

        nama_mk = (
            _label_mata_kuliah(mk)
            if mk
            else jadwal.get("mata_kuliah", "Mata Kuliah")
        )

        with st.container(border=True):

            kolom1, kolom2 = st.columns([4, 1])

            with kolom1:

                st.markdown(f"**{nama_mk}**")

                st.caption(
                    f"📅 {jadwal.get('hari', '-')}"
                    f" · ⏰ {jadwal.get('jam_mulai', '-')}"
                    f"–{jadwal.get('jam_selesai', '-')}"
                    f" · 📍 {jadwal.get('ruangan') or '-'}"
                )

            with kolom2:

                if st.button(
                    "🗑️",
                    key=f"hapus_jadwal_{jadwal.get('id')}",
                    help="Hapus jadwal",
                ):

                    jadwal_id = jadwal.get("id")

                    data["jadwal"] = [
                        item
                        for item in data["jadwal"]
                        if item.get("id") != jadwal_id
                    ]

                    _simpan_perubahan(data)
                    st.rerun()


# ============================================================
# 7. EDIT JADWAL
# ============================================================

def _render_edit_jadwal(data):

    daftar_jadwal = data["jadwal"]
    daftar_mk = data["mata_kuliah"]

    if not daftar_jadwal or not daftar_mk:
        return

    with st.expander("✏️ Edit Jadwal Kuliah"):

        pilihan = st.selectbox(
            "Pilih Jadwal",
            daftar_jadwal,
            format_func=lambda item: (
                f"{item.get('hari', '-')}: "
                f"{item.get('mata_kuliah', 'Mata Kuliah')} "
                f"({item.get('jam_mulai', '-')})"
            ),
            key="pilih_edit_jadwal",
        )

        mk_lama = _ambil_mata_kuliah(
            data,
            pilihan.get("mata_kuliah_id"),
        )

        if not mk_lama:
            st.warning(
                "Mata kuliah terkait tidak ditemukan. "
                "Jadwal perlu diperiksa."
            )
            return

        daftar_label = [_label_mata_kuliah(mk) for mk in daftar_mk]

        indeks_awal = next(
            (
                i for i, mk in enumerate(daftar_mk)
                if mk.get("id") == mk_lama.get("id")
            ),
            0,
        )

        with st.form("form_edit_jadwal"):

            nama_mk = st.selectbox(
                "Mata Kuliah",
                daftar_label,
                index=indeks_awal,
            )

            kolom1, kolom2 = st.columns(2)

            with kolom1:
                hari = st.selectbox(
                    "Hari",
                    HARI,
                    index=(
                        HARI.index(pilihan["hari"])
                        if pilihan.get("hari") in HARI
                        else 0
                    ),
                )

                jam_mulai = st.time_input(
                    "Jam Mulai",
                    value=time.fromisoformat(
                        pilihan.get("jam_mulai", "07:00")
                    ),
                )

            with kolom2:
                ruangan = st.text_input(
                    "Ruangan",
                    value=pilihan.get("ruangan", ""),
                )

                jam_selesai = st.time_input(
                    "Jam Selesai",
                    value=time.fromisoformat(
                        pilihan.get("jam_selesai", "09:00")
                    ),
                )

            submitted = st.form_submit_button(
                "Simpan Perubahan",
                type="primary",
                use_container_width=True,
            )

            if submitted:

                mk_baru = daftar_mk[daftar_label.index(nama_mk)]

                if jam_mulai >= jam_selesai:
                    st.error(
                        "Jam selesai harus lebih besar dari jam mulai."
                    )

                else:
                    bentrok = _cek_bentrok(
                        data,
                        hari,
                        jam_mulai,
                        jam_selesai,
                        exclude_id=pilihan.get("id"),
                    )

                    if bentrok:
                        st.error(
                            f"Jadwal tidak dapat diperbarui: {bentrok}"
                        )

                    else:
                        pilihan.update({
                            "mata_kuliah_id": mk_baru["id"],
                            "mata_kuliah": mk_baru["nama"],
                            "hari": hari,
                            "jam_mulai": _format_jam(jam_mulai),
                            "jam_selesai": _format_jam(jam_selesai),
                            "ruangan": ruangan.strip(),
                        })

                        _simpan_perubahan(data)

                        st.success("Jadwal berhasil diperbarui.")
                        st.rerun()


# ============================================================
# 8. RENDER HALAMAN UTAMA ACADEMIC PLANNER
# ============================================================

def render_academic_planner(data):
    """
    Menampilkan halaman pengelolaan mata kuliah
    dan jadwal kuliah.

    Parameter:
        data (dict): Data akademik aplikasi Schedulify.
    """

    if not isinstance(data, dict):
        st.error("Format data akademik tidak valid.")
        return

    data.setdefault("mata_kuliah", [])
    data.setdefault("jadwal", [])
    data.setdefault("tugas", [])
    data.setdefault("activities", [])

    st.markdown(
        """
        <div style="
            padding: 18px 20px;
            border-radius: 14px;
            background: linear-gradient(135deg, #F0EDFF, #FAF8FF);
            margin-bottom: 20px;
        ">
            <div style="
                font-size: 1.25rem;
                font-weight: 800;
                color: #5141B8;
            ">
                Academic Planner
            </div>
            <div style="
                color: #817B91;
                font-size: .88rem;
                margin-top: 4px;
            ">
                Kelola mata kuliah dan atur jadwal perkuliahanmu.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Ringkasan.
    total_mk = len(data["mata_kuliah"])
    total_sks = sum(
        int(mk.get("sks", 0))
        for mk in data["mata_kuliah"]
    )
    total_jadwal = len(data["jadwal"])

    c1, c2, c3 = st.columns(3)

    c1.metric("Mata Kuliah", total_mk)
    c2.metric("Total SKS", total_sks)
    c3.metric("Jadwal Kuliah", total_jadwal)

    st.divider()

    tab1, tab2 = st.tabs([
        "📚 Mata Kuliah",
        "🗓️ Jadwal Kuliah",
    ])

    with tab1:

        _render_mata_kuliah(data)

        _render_edit_mata_kuliah(data)

        _render_import_csv(data)

    with tab2:

        _render_jadwal(data)

        _render_edit_jadwal(data)
