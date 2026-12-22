import json
from pathlib import Path

import pandas as pd
import streamlit as st

from core.models import Activity


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

KOLOM_DATA = ["name", "start", "end", "weight"]

PILIHAN_ALGORITMA = {
    "Greedy Earliest Finish Time (EFT)": "eft",
    "Greedy Earliest Start Time (EST)": "est",
    "Greedy Shortest Duration First (SDF)": "sdf",
    "Interval Partitioning (Multi-Ruangan)": "interval",
    "Pewarnaan Graf Welsh-Powell": "welsh_powell",
}


def _ke_menit(waktu):
    """Mengubah waktu HH:MM menjadi menit sejak tengah malam."""
    if pd.isna(waktu):
        raise ValueError("Waktu tidak boleh kosong.")

    if isinstance(waktu, (int, float)):
        return int(waktu)

    waktu = str(waktu).strip()

    try:
        jam, menit = waktu.split(":")
        jam = int(jam)
        menit = int(menit)

        if not (0 <= jam <= 23 and 0 <= menit <= 59):
            raise ValueError

        return jam * 60 + menit
    except ValueError:
        raise ValueError(
            f"Format waktu '{waktu}' tidak valid. Gunakan HH:MM."
        )


def _format_waktu(menit):
    """Mengubah menit sejak tengah malam menjadi HH:MM."""
    jam = menit // 60
    sisa_menit = menit % 60
    return f"{jam:02d}:{sisa_menit:02d}"


def _validasi_dan_buat_aktivitas(data):
    """Memvalidasi DataFrame dan mengubahnya menjadi list Activity."""
    if data.empty:
        return []

    data = data.copy()

    for kolom in ["name", "start", "end"]:
        if kolom not in data.columns:
            raise ValueError(f"Kolom '{kolom}' tidak ditemukan.")

    if "weight" not in data.columns:
        data["weight"] = 1

    aktivitas = []
    nama_terpakai = set()

    for indeks, baris in data.iterrows():
        nama = str(baris["name"]).strip()

        if not nama or nama.lower() == "nan":
            raise ValueError(
                f"Nama aktivitas pada baris {indeks + 1} kosong."
            )

        if nama.casefold() in nama_terpakai:
            raise ValueError(f"Nama aktivitas '{nama}' duplikat.")

        nama_terpakai.add(nama.casefold())

        mulai = _ke_menit(baris["start"])
        selesai = _ke_menit(baris["end"])

        if selesai <= mulai:
            raise ValueError(
                f"Waktu selesai aktivitas '{nama}' harus "
                "lebih besar daripada waktu mulai."
            )

        try:
            bobot = int(baris["weight"])
        except (ValueError, TypeError):
            raise ValueError(
                f"Bobot aktivitas '{nama}' harus berupa bilangan bulat."
            )

        if bobot < 1:
            raise ValueError(
                f"Bobot aktivitas '{nama}' minimal 1."
            )

        aktivitas.append(
            Activity(
                name=nama,
                start=mulai,
                end=selesai,
                weight=bobot,
            )
        )

    return aktivitas


def _baca_file(file):
    """Membaca file CSV atau JSON menjadi DataFrame."""
    nama_file = file.name.lower()

    if nama_file.endswith(".csv"):
        return pd.read_csv(file)

    if nama_file.endswith(".json"):
        data = json.load(file)

        if isinstance(data, dict):
            data = data.get(
                "activities",
                data.get("kegiatan", data)
            )

        if not isinstance(data, list):
            raise ValueError(
                "Format JSON harus berupa daftar aktivitas."
            )

        return pd.DataFrame(data)

    raise ValueError("Format file harus CSV atau JSON.")


def _muat_dataset_contoh():
    """Memuat dataset contoh dari folder data."""
    file_csv = DATA_DIR / "sample_data.csv"

    if not file_csv.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {file_csv}"
        )

    return pd.read_csv(file_csv)


def cari_bentrok(daftar, mulai, selesai):
    """Kegiatan pertama yang waktunya beririsan dengan mulai-selesai, atau None."""
    awal, akhir = mulai.strftime("%H:%M"), selesai.strftime("%H:%M")
    return next(
        (d for d in daftar if awal < d["end"] and d["start"] < akhir), None)


def render_input_panel(tampil_algoritma=True, kuliah=()):
    """
    Menampilkan panel input aktivitas langsung di halaman utama.

    Returns:
        tuple[list[Activity], str]:
            Daftar aktivitas dan algoritma yang dipilih.
    """
    if "activities_data" not in st.session_state:
        st.session_state.activities_data = []

    col_form, col_import = st.columns([1.35, 1], gap="medium")

    # ==================================================
    # KOLOM KIRI: INPUT AKTIVITAS
    # ==================================================
    with col_form:
        with st.container(border=True):
            st.markdown(
                '<div class="ui-card-title">Input Aktivitas</div>',
                unsafe_allow_html=True,
            )

            with st.form("form_aktivitas", clear_on_submit=True):
                row1_kiri, row1_kanan = st.columns([2, 1])
                with row1_kiri:
                    nama = st.text_input("Nama Aktivitas", placeholder="Mis. Rapat Tim")
                with row1_kanan:
                    bobot = st.number_input("Bobot", min_value=1, value=1, step=1)

                row2_kiri, row2_kanan = st.columns(2)
                with row2_kiri:
                    waktu_mulai = st.time_input(
                        "Waktu Mulai",
                        value=pd.Timestamp("09:00").time(),
                    )
                with row2_kanan:
                    waktu_selesai = st.time_input(
                        "Waktu Selesai",
                        value=pd.Timestamp("10:00").time(),
                    )

                tambah = st.form_submit_button(
                    "Tambah Aktivitas",
                    type="primary",
                    use_container_width=True,
                )

                if tambah:
                    bersih = nama.strip()
                    if not bersih:
                        st.error("Nama aktivitas wajib diisi.")
                    elif waktu_selesai <= waktu_mulai:
                        st.error("Waktu selesai harus setelah waktu mulai.")
                    elif any(
                        d["name"].casefold() == bersih.casefold()
                        for d in st.session_state.activities_data
                    ):
                        st.error(f"Aktivitas '{bersih}' sudah ada.")
                    elif lawan := cari_bentrok(
                        st.session_state.activities_data + list(kuliah),
                        waktu_mulai, waktu_selesai
                    ):
                        st.error(
                            f"Bertabrakan dengan '{lawan['name']}' "
                            f"({lawan['start']}-{lawan['end']}). Silakan ganti jamnya."
                        )
                    else:
                        st.session_state.activities_data.append({
                            "name": bersih,
                            "start": waktu_mulai.strftime("%H:%M"),
                            "end": waktu_selesai.strftime("%H:%M"),
                            "weight": int(bobot),
                        })
                        st.success("Aktivitas berhasil ditambahkan.")
                        st.rerun()

    # ==================================================
    # KOLOM KANAN: IMPOR DATASET & AKSI CEPAT
    # ==================================================
    with col_import:
        with st.container(border=True):
            st.markdown(
                '<div class="ui-card-title">Impor Dataset</div>',
                unsafe_allow_html=True,
            )

            file_upload = st.file_uploader(
                "Upload CSV atau JSON",
                type=["csv", "json"],
            )

            if file_upload is not None:
                if st.button("Impor File", type="primary", use_container_width=True):
                    try:
                        df_upload = _baca_file(file_upload)
                        aktivitas_upload = _validasi_dan_buat_aktivitas(df_upload)

                        st.session_state.activities_data = [
                            {
                                "name": a.name,
                                "start": _format_waktu(a.start),
                                "end": _format_waktu(a.end),
                                "weight": a.weight,
                            }
                            for a in aktivitas_upload
                        ]

                        st.success("File berhasil diimpor.")
                        st.rerun()

                    except Exception as error:
                        st.error(str(error))

            kolom_tombol = st.columns(2)

            with kolom_tombol[0]:
                if st.button("Load Contoh", use_container_width=True):
                    try:
                        df_contoh = _muat_dataset_contoh()
                        aktivitas_contoh = _validasi_dan_buat_aktivitas(df_contoh)

                        st.session_state.activities_data = [
                            {
                                "name": a.name,
                                "start": _format_waktu(a.start),
                                "end": _format_waktu(a.end),
                                "weight": a.weight,
                            }
                            for a in aktivitas_contoh
                        ]

                        st.success("Dataset contoh berhasil dimuat.")
                        st.rerun()

                    except Exception as error:
                        st.error(f"Gagal memuat dataset: {error}")

            with kolom_tombol[1]:
                if st.button("Reset", use_container_width=True):
                    st.session_state.activities_data = []
                    st.rerun()

    # ==================================================
    # TABEL AKTIVITAS & PILIHAN ALGORITMA
    # ==================================================
    with st.container(border=True):
        st.markdown(
            '<div class="ui-card-title">Tabel Aktivitas</div>',
            unsafe_allow_html=True,
        )

        df_awal = pd.DataFrame(
            st.session_state.activities_data,
            columns=KOLOM_DATA,
        )

        df_edit = st.data_editor(
            df_awal,
            num_rows="dynamic",
            use_container_width=True,
            key="editor_aktivitas",
            column_config={
                "name": st.column_config.TextColumn(
                    "Nama Aktivitas",
                    required=True,
                ),
                "start": st.column_config.TextColumn(
                    "Mulai (HH:MM)",
                    required=True,
                ),
                "end": st.column_config.TextColumn(
                    "Selesai (HH:MM)",
                    required=True,
                ),
                "weight": st.column_config.NumberColumn(
                    "Bobot",
                    min_value=1,
                    step=1,
                    required=True,
                ),
            },
        )

        try:
            aktivitas = _validasi_dan_buat_aktivitas(df_edit)

            st.session_state.activities_data = [
                {
                    "name": a.name,
                    "start": _format_waktu(a.start),
                    "end": _format_waktu(a.end),
                    "weight": a.weight,
                }
                for a in aktivitas
            ]

            bentrok = [
                f"'{a.name}' dan '{b.name}'"
                for i, a in enumerate(aktivitas)
                for b in aktivitas[i + 1:]
                if a.conflicts_with(b)
            ]
            if bentrok:
                st.warning(
                    "Ada kegiatan yang bertabrakan, silakan ganti jamnya: "
                    + ", ".join(bentrok[:5])
                )

        except Exception as error:
            st.error(f"Validasi aktivitas: {error}")
            aktivitas = []

        pilihan_algoritma = None
        if tampil_algoritma:
            pilihan_label = st.selectbox(
                "Pilih Algoritma Penjadwalan",
                options=list(PILIHAN_ALGORITMA.keys()),
            )
            pilihan_algoritma = PILIHAN_ALGORITMA[pilihan_label]

    return aktivitas, pilihan_algoritma
