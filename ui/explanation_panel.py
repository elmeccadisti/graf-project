import streamlit as st

from core.models import ScheduleResult

MINI_OK = """
<svg viewBox="0 0 24 24" width="20" height="20" style="flex-shrink:0" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="4" width="16" height="16" rx="5" transform="rotate(45 12 12)" fill="#36C2A7"/>
  <circle cx="9.2" cy="11" r="1.2" fill="#183A37"/>
  <circle cx="14.8" cy="11" r="1.2" fill="#183A37"/>
  <path d="M9.6 14 Q12 16.5 14.4 14" stroke="#183A37" stroke-width="1.3" stroke-linecap="round" fill="none"/>
</svg>
"""

MINI_NO = """
<svg viewBox="0 0 24 24" width="20" height="20" style="flex-shrink:0" xmlns="http://www.w3.org/2000/svg">
  <path d="M12 3 L21 19 L3 19 Z" fill="#F26B93" stroke="#F26B93" stroke-width="3" stroke-linejoin="round"/>
  <circle cx="9.5" cy="12.5" r="1.2" fill="#3B1D2A"/>
  <circle cx="14.5" cy="12.5" r="1.2" fill="#3B1D2A"/>
  <ellipse cx="12" cy="15.8" rx="1.9" ry="1.2" fill="#3B1D2A"/>
</svg>
"""


def render_explanation(result: ScheduleResult) -> None:
    """Menampilkan alasan keputusan tiap langkah dengan gaya pill pastel."""
    if not result.steps:
        st.info("Belum ada langkah untuk ditampilkan. Jalankan algoritma terlebih dahulu.")
        return

    jumlah_diterima = sum(1 for s in result.steps if s.decision == "accepted")
    jumlah_ditolak = len(result.steps) - jumlah_diterima
    st.caption(
        f"Algoritma: **{result.algorithm}** · {len(result.steps)} langkah · "
        f"{jumlah_diterima} diterima · {jumlah_ditolak} ditolak"
    )

    with st.expander("Lihat langkah-langkah keputusan", expanded=True):
        html_steps = []
        for nomor, step in enumerate(result.steps, start=1):
            if step.decision == "accepted":
                cls, icon = "step-pill step-accepted", MINI_OK
            else:
                cls, icon = "step-pill step-rejected", MINI_NO
            html_steps.append(
                f'<div class="{cls}">{icon}<span><b>Langkah {nomor}.</b> {step.reason}</span></div>'
            )
        st.markdown("".join(html_steps), unsafe_allow_html=True)


# Alias agar kompatibel jika dipanggil dari demo_app.py / ui_preview.py
render_explanation_panel = render_explanation
