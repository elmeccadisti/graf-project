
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


def render_input_panel():
    """
    Menampilkan panel input aktivitas.

    Returns:
        tuple[list[Activity], str]:
            Daftar aktivitas dan algoritma yang dipilih.
    """

    if "activities_data" not in st.session_state:
        st.session_state.activities_data = []

    st.sidebar.header("Input Aktivitas")

    with st.sidebar.form("form_aktivitas", clear_on_submit=True):
        nama = st.text_input("Nama Aktivitas")
        waktu_mulai = st.time_input(
            "Waktu Mulai",
            value=pd.Timestamp("09:00").time()
        )
        waktu_selesai = st.time_input(
            "Waktu Selesai",
            value=pd.Timestamp("10:00").time()
        )
        bobot = st.number_input(
            "Bobot",
            min_value=1,
            value=1,
            step=1
        )

        tambah = st.form_submit_button("Tambah Aktivitas")

        if tambah:
            if not nama.strip():
                st.sidebar.error("Nama aktivitas wajib diisi.")
            elif waktu_selesai <= waktu_mulai:
                st.sidebar.error(
                    "Waktu selesai harus setelah waktu mulai."
                )
            else:
                st.session_state.activities_data.append({
                    "name": nama.strip(),
                    "start": waktu_mulai.strftime("%H:%M"),
                    "end": waktu_selesai.strftime("%H:%M"),
                    "weight": int(bobot),
                })
                st.sidebar.success("Aktivitas berhasil ditambahkan.")

    st.sidebar.divider()
    st.sidebar.subheader("Impor Dataset")

    file_upload = st.sidebar.file_uploader(
        "Upload CSV atau JSON",
        type=["csv", "json"]
    )

    if file_upload is not None:
        if st.sidebar.button("Impor File"):
            try:
                df_upload = _baca_file(file_upload)
                aktivitas_upload = _validasi_dan_buat_aktivitas(
                    df_upload
                )

                st.session_state.activities_data = [
                    {
                        "name": a.name,
                        "start": _format_waktu(a.start),
                        "end": _format_waktu(a.end),
                        "weight": a.weight,
                    }
                    for a in aktivitas_upload
                ]

                st.sidebar.success("File berhasil diimpor.")
                st.rerun()

            except Exception as error:
                st.sidebar.error(str(error))

    kolom_tombol = st.sidebar.columns(2)

    with kolom_tombol[0]:
        if st.button("Load Contoh", use_container_width=True):
            try:
                df_contoh = _muat_dataset_contoh()
                aktivitas_contoh = _validasi_dan_buat_aktivitas(
                    df_contoh
                )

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

    st.subheader("Tabel Aktivitas")

    df_awal = pd.DataFrame(
        st.session_state.activities_data,
        columns=KOLOM_DATA
    )

    df_edit = st.data_editor(
        df_awal,
        num_rows="dynamic",
        use_container_width=True,
        key="editor_aktivitas",
        column_config={
            "name": st.column_config.TextColumn(
                "Nama Aktivitas",
                required=True
            ),
            "start": st.column_config.TextColumn(
                "Mulai (HH:MM)",
                required=True
            ),
            "end": st.column_config.TextColumn(
                "Selesai (HH:MM)",
                required=True
            ),
            "weight": st.column_config.NumberColumn(
                "Bobot",
                min_value=1,
                step=1,
                required=True
            ),
        }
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

    except Exception as error:
        st.error(f"Validasi aktivitas: {error}")
        aktivitas = []

    st.divider()

    pilihan_label = st.selectbox(
        "Pilih Algoritma Penjadwalan",
        options=list(PILIHAN_ALGORITMA.keys())
    )

    pilihan_algoritma = PILIHAN_ALGORITMA[pilihan_label]

    return aktivitas, pilihan_algoritma
