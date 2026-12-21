import streamlit as st
import pandas as pd

from ui.browser_storage import baca_data, simpan_data


st.set_page_config(
    page_title="Uji Browser Storage",
    page_icon="💾",
    layout="centered",
)

st.title("Uji Penyimpanan Schedulify")

if st.button("Simpan Data Contoh"):
    data_contoh = {
        "mata_kuliah": [
            {"nama": "Matematika Diskrit", "sks": 3},
            {"nama": "Struktur Data", "sks": 3},
        ],
        "tugas": [
            {"nama": "Tugas Graf", "status": "Belum selesai"}
        ],
    }

    if simpan_data(data_contoh):
        st.success("Perintah penyimpanan berhasil dijalankan.")
    else:
        st.error("Penyimpanan gagal.")


st.divider()
st.subheader("Baca Data Tersimpan")

if st.button("Baca Data"):
    data = baca_data()

    if data is None:
        st.warning("Data belum ditemukan.")
    else:
        st.success("Data berhasil dibaca!")

        st.write("**Mata Kuliah**")
        if data.get("mata_kuliah"):
            st.dataframe(
                pd.DataFrame(data["mata_kuliah"]),
                hide_index=True,
                use_container_width=True,
            )

        st.write("**Tugas**")
        if data.get("tugas"):
            st.dataframe(
                pd.DataFrame(data["tugas"]),
                hide_index=True,
                use_container_width=True,
            )