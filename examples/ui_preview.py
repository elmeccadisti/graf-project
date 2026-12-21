"""Preview mandiri seluruh komponen visualisasi dengan data dummy.

Jalankan dari root repository:
    streamlit run examples/ui_preview.py

Berguna untuk Anggota 2 melihat tampilan sebelum integrasi, dan untuk debugging.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.dirname(__file__) not in sys.path:
    sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st  # noqa: E402

from dummy_data import dummy_comparison, dummy_eft_result  # noqa: E402
from ui._common import empty_state, inject_css, section_title  # noqa: E402
from ui.comparison_panel import render_comparison_panel  # noqa: E402
from ui.explanation_panel import render_explanation_panel, render_step_by_step  # noqa: E402
from ui.stats_panel import render_stats_panel  # noqa: E402
from ui.timeline import render_timeline  # noqa: E402

st.set_page_config(page_title="Preview UI Penjadwalan", page_icon="🗓️", layout="wide")
inject_css()

st.title("Preview Komponen Visualisasi")
st.caption("Semua data pada halaman ini adalah DUMMY untuk pengujian tampilan, bukan hasil algoritma nyata.")

show_data = st.sidebar.toggle("Tampilkan data dummy", value=True)
result = dummy_eft_result() if show_data else None

tab_overview, tab_gantt, tab_explain, tab_compare, tab_empty = st.tabs(
    ["Ringkasan", "Gantt Chart", "Penjelasan", "Perbandingan", "Empty states"]
)

with tab_overview:
    if result is None:
        empty_state("Belum ada jadwal untuk ditampilkan.", "Aktifkan data dummy di sidebar.")
    else:
        render_stats_panel(result)

with tab_gantt:
    if result is None:
        empty_state("Belum ada jadwal untuk ditampilkan.", "Aktifkan data dummy di sidebar.")
    else:
        render_timeline(result)

with tab_explain:
    if result is None:
        empty_state("Belum ada langkah keputusan.", "Aktifkan data dummy di sidebar.")
    else:
        left, right = st.columns([1, 1])
        with left:
            render_explanation_panel(result)
        with right:
            render_step_by_step(result, key="preview_step")

with tab_compare:
    render_comparison_panel(dummy_comparison() if show_data else None)

with tab_empty:
    section_title("Kondisi kosong", "Setiap komponen menangani data kosong dengan pesan informatif.")
    from dataclasses import replace
    empty = replace(dummy_eft_result(), accepted=[], rejected=[], steps=[])
    render_timeline(empty)
    render_explanation_panel(empty)
    render_stats_panel(empty)
    render_comparison_panel({})
