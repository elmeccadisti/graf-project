# Panduan Integrasi UI (untuk Anggota 2)

Dokumen ini menjelaskan cara memanggil seluruh komponen visualisasi dari `app.py`. Anda tidak perlu menyalin atau mengubah kode internal modul `ui/`.

## 1. Modul dan fungsi publik

| Modul | Fungsi publik | Parameter utama | Input |
|---|---|---|---|
| `ui/timeline.py` | `render_timeline` | `title`, `height`, `show_legend`, `group_by_room` | `ScheduleResult` |
| `ui/explanation_panel.py` | `render_explanation_panel` | `title`, `show_decision_history` | `ScheduleResult` |
| `ui/explanation_panel.py` | `render_step_by_step` | `key`, `show_timeline` | `ScheduleResult` |
| `ui/stats_panel.py` | `render_stats_panel` | `title`, `show_donut`, `show_utilization` | `ScheduleResult` |
| `ui/stats_panel.py` | `render_utilization_chart` | `title`, `height` | `dict` (summary) |
| `ui/comparison_panel.py` | `render_comparison_panel` | `title`, `height` | `dict[str, ScheduleResult]` atau `list[ScheduleResult]` |

Helper bersama ada di `ui/_common.py` (tema, CSS, format waktu). Tidak perlu dipanggil langsung dari `app.py`.

## 2. Tipe data yang diterima

- **Waktu**: integer menit sejak 00:00 (`09:00` = `540`). Jangan kirim string.
- **`ScheduleResult`**: `algorithm`, `accepted`, `rejected`, `steps`, `rooms` (sesuai kontrak di `core/models.py`).
- **`rooms`**: `dict[str, int]` yang memetakan nama kegiatan ke nomor ruang (mulai dari 1). Jika `None`, Gantt tidak dikelompokkan per ruang.
- **`comparison_results`**: `dict` dengan kunci nama algoritma, atau `list` berisi `ScheduleResult` (nama diambil dari atribut `algorithm`).

## 3. Contoh import

```python
from ui.timeline import render_timeline
from ui.explanation_panel import render_explanation_panel, render_step_by_step
from ui.stats_panel import render_stats_panel
from ui.comparison_panel import render_comparison_panel
```

## 4. Contoh pemanggilan dalam tab Streamlit

```python
import streamlit as st
from ui.timeline import render_timeline
from ui.explanation_panel import render_explanation_panel, render_step_by_step
from ui.stats_panel import render_stats_panel
from ui.comparison_panel import render_comparison_panel

# `result` berasal dari algoritma utama (Anggota 1)
# `comparison_results` berasal dari eksekusi beberapa algoritma pada data yang sama

tab_stat, tab_gantt, tab_explain, tab_compare = st.tabs(
    ["Ringkasan", "Gantt Chart", "Penjelasan", "Perbandingan"]
)

with tab_stat:
    render_stats_panel(result)

with tab_gantt:
    render_timeline(result)

with tab_explain:
    left, right = st.columns(2)
    with left:
        render_explanation_panel(result)
    with right:
        render_step_by_step(result, key="step_slider")

with tab_compare:
    render_comparison_panel(comparison_results)
```

Jika `render_step_by_step` dipanggil lebih dari sekali di halaman yang sama, berikan `key` yang berbeda.

## 5. Contoh dengan data dummy (tanpa algoritma)

```python
from examples.dummy_data import dummy_eft_result, dummy_comparison
result = dummy_eft_result()
render_stats_panel(result)
render_comparison_panel(dummy_comparison())
```

Data dummy hanya untuk pengujian tampilan. Jangan menampilkannya sebagai hasil nyata.

## 6. Perilaku empty state

Setiap fungsi menampilkan kartu informatif bila data kosong (tanpa kegiatan, tanpa langkah, atau `comparison_results` kosong/`None`). Anda tidak perlu menulis pengecekan tambahan di `app.py`.

## 7. Dependensi dan status integrasi

- **`core/stats.py`** (Anggota 1): `ui/stats_panel.py` mencoba memanggil `summarize(result)`. Fungsi ini diharapkan mengembalikan dict dengan kunci `accepted_count`, `rejected_count`, `used_minutes`, `span_minutes`, `utilization_pct`. Sampai modul itu tersedia, fungsi cadangan `_fallback_summary` dipakai. **Saat `core/stats.py` sudah ada, hapus `_fallback_summary` dan pastikan `summarize` mengembalikan kunci di atas.** Jika nama fungsinya berbeda, ubah satu baris impor di `ui/stats_panel.py`.
- **`core/models.py`** (Anggota 1): `examples/dummy_data.py` memakai kontrak ini dan memiliki fallback identik jika file belum ada.
- **Streamlit**: modul memakai `width="stretch"` dan jatuh ke `use_container_width` untuk versi lama, melalui helper `show_plot` dan `show_table`.

## 8. Preview mandiri

```bash
streamlit run examples/ui_preview.py
```

Halaman ini menampilkan seluruh komponen, termasuk empty state, dengan data dummy.
