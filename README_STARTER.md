# Schedulify — UI Starter

Starter ini berisi komponen UI untuk peran Anggota 3 (Visualization & UX Engineer).

## Isi
- `ui/timeline.py`: Gantt chart Plotly.
- `ui/explanation_panel.py`: penjelasan setiap langkah greedy.
- `ui/stats_panel.py`: kartu metrik dan donut chart.
- `ui/comparison_panel.py`: tabel dan bar chart perbandingan algoritma.
- `.streamlit/config.toml`: tema lavender/pastel.
- `demo_app.py`: aplikasi demo mandiri untuk preview komponen.

## Menjalankan demo
Pastikan Python sudah terpasang, lalu jalankan:

```bash
pip install streamlit plotly pandas
streamlit run demo_app.py
```

## Integrasi ke aplikasi utama
`demo_app.py` hanya untuk preview. Saat integrasi, Anggota 2 dapat mengimpor fungsi berikut dari `ui`:

```python
from ui.timeline import render_timeline
from ui.explanation_panel import render_explanation_panel
from ui.stats_panel import render_stats_panel
from ui.comparison_panel import render_algorithm_comparison
```

Kontrak data mengikuti rencana proyek:
- `Activity(name, start, end, weight=1)`, dengan waktu berupa menit sejak 00:00.
- `Step(activity, decision, reason)`.
- `ScheduleResult(algorithm, accepted, rejected, steps, rooms=None)`.

Panel statistik menerima argumen opsional `statistics` berupa dictionary dengan key `accepted_count`, `rejected_count`, `used_minutes`, dan `utilization`. Jika belum diberikan, panel menghitung statistik dasar dari `ScheduleResult`.

**Catatan:** angka pada `demo_app.py` adalah data contoh, bukan hasil algoritma produksi. Ganti dengan hasil asli setelah integrasi.
