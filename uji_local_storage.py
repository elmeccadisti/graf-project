
import streamlit as st
from streamlit_local_storage import LocalStorage


st.set_page_config(
    page_title="Uji Local Storage",
    page_icon="💾",
    layout="centered",
)

st.title("Uji Penyimpanan Browser")
st.write(
    "Halaman sementara untuk memastikan data dapat "
    "disimpan dan dibaca dari browser."
)

local_storage = LocalStorage()

st.subheader("1. Simpan data")

kunci = st.text_input(
    "Nama kunci",
    value="schedulify_uji",
)

nilai = st.text_input(
    "Isi data",
    value="Data pertama Schedulify",
)

if st.button("Simpan ke Browser", type="primary"):
    if not kunci.strip():
        st.error("Nama kunci tidak boleh kosong.")
    else:
        local_storage.setItem(kunci.strip(), nilai)
        st.success(
            "Perintah penyimpanan sudah dikirim ke browser."
        )

st.divider()

st.subheader("2. Baca data dari Browser")

if kunci.strip():
    hasil = local_storage.getItem(kunci.strip())

    if hasil is not None:
        st.success("Data ditemukan!")
        st.write("Isi data:")
        st.code(str(hasil))
    else:
        st.info(
            "Data belum terbaca. Jika baru menyimpan, "
            "coba muat ulang halaman."
        )
else:
    st.warning("Masukkan nama kunci terlebih dahulu.")
