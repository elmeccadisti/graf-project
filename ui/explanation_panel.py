import streamlit as st

from core.models import ScheduleResult


def render_explanation(result: ScheduleResult) -> None:
    """Menampilkan alasan keputusan tiap langkah. Dipanggil Anggota 2 dari app.py."""
    if not result.steps:
        st.info("Belum ada langkah untuk ditampilkan. Jalankan algoritma terlebih dahulu.")
        return

    jumlah_diterima = sum(1 for s in result.steps if s.decision == "accepted")
    jumlah_ditolak = len(result.steps) - jumlah_diterima
    st.caption(
        f"Algoritma: {result.algorithm} · {len(result.steps)} langkah · "
        f"✅ {jumlah_diterima} diterima · ❌ {jumlah_ditolak} ditolak"
    )

    with st.expander("Lihat langkah-langkah keputusan", expanded=True):
        for nomor, step in enumerate(result.steps, start=1):
            teks = f"**Langkah {nomor}.** {step.reason}"
            if step.decision == "accepted":
                st.success(teks, icon="✅")
            else:
                st.error(teks, icon="❌")