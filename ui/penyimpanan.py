"""Sinkronisasi data planner dengan localStorage browser."""
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_komponen = components.declare_component(
    "penyimpanan_schedulify",
    path=str(Path(__file__).parent / "komponen_penyimpanan"),
)


def sinkronkan_data(salin_data):
    """
    Muat data sekali dari browser, lalu tulis isi sesi ke browser di tiap run.
    Mengembalikan False selama data belum siap, agar data lama tidak tertimpa.
    """
    if "academic_data" in st.session_state:
        _komponen(
            data=json.dumps(st.session_state["academic_data"], ensure_ascii=False),
            key="penyimpanan",
            default=None,
        )
        return True

    hasil = _komponen(data=None, key="penyimpanan", default=None)

    if hasil is None:
        st.info("Memuat data dari browser...")
        return False

    if hasil["gagal"]:
        st.error("Browser memblokir penyimpanan lokal, data tidak bisa dimuat.")
        return False

    try:
        data = json.loads(hasil["data"]) if hasil["data"] else {}
    except json.JSONDecodeError:
        st.error("Data tersimpan rusak dan tidak ditimpa.")
        return False

    st.session_state["academic_data"] = salin_data(data)
    st.rerun()
