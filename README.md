# Scheduler Dashboard

Dashboard interaktif untuk menjadwalkan kegiatan yang tidak saling bentrok, dibangun dengan Python, Streamlit, dan Plotly. Pengguna dapat memasukkan kegiatan secara manual atau dari berkas CSV/JSON, menjalankan algoritma greedy, lalu memeriksa setiap keputusan melalui Gantt chart, panel alasan, dan statistik.

## Project Overview

Aplikasi ini dibuat sebagai proyek kelompok. Modul algoritma, input, dan visualisasi dikerjakan secara paralel dengan kontrak data yang disepakati di awal.

## Background

Penjadwalan kegiatan dengan waktu mulai dan selesai sering memunculkan bentrok. Pendekatan greedy memilih kegiatan satu per satu dengan aturan sederhana, dan dashboard ini membuat setiap langkah pemilihan dapat dilihat dan dijelaskan.

## Objectives

- Menampilkan jadwal hasil algoritma secara visual.
- Menjelaskan alasan setiap keputusan diterima atau ditolak.
- Membandingkan beberapa algoritma pada data yang sama.

## Features

- Gantt chart dengan status diterima dan ditolak, tooltip, dan legenda.
- Panel riwayat keputusan dan mode langkah demi langkah.
- Panel statistik: kegiatan diterima, ditolak, durasi terpakai, dan utilisasi waktu.
- Panel perbandingan algoritma dengan tabel, bar chart, dan insight.
- Empty state untuk seluruh komponen.

## Algorithm Overview

- **Greedy Earliest Finish Time**: urutkan berdasarkan jam selesai, lalu pilih kegiatan yang tidak bentrok dengan kegiatan terakhir yang dipilih. Kegiatan yang selesai tepat saat kegiatan lain mulai tidak dianggap bentrok.
- **Earliest Start First** dan **Shortest Duration First**: algoritma pembanding (implementasi di `core/`).
- **Interval Partitioning**: menentukan jumlah ruang minimum; hasilnya ditampilkan per ruang.

## Dashboard Interface

Tampilan menggunakan palet lavender pastel, kartu membulat, dan tab untuk memisahkan ringkasan, Gantt, penjelasan, dan perbandingan.

## Visualization Components

| Komponen | Fungsi |
|---|---|
| `render_timeline` | Gantt chart |
| `render_explanation_panel` | Riwayat keputusan |
| `render_step_by_step` | Mode langkah demi langkah |
| `render_stats_panel` | Empat metrik, donut, dan gauge |
| `render_utilization_chart` | Gauge utilisasi waktu |
| `render_comparison_panel` | Perbandingan algoritma |

Detail parameter ada di `docs/ui_integration_guide.md`.

## Technology Stack

Python 3, Streamlit, Plotly, pandas, pytest.

## Project Structure

```
scheduler-dashboard/
├── app.py                    # entry point (Anggota 2)
├── core/                     # algoritma dan statistik (Anggota 1)
├── ui/                       # komponen visualisasi (Anggota 3)
│   ├── _common.py            # tema, CSS, format waktu
│   ├── timeline.py
│   ├── explanation_panel.py
│   ├── stats_panel.py
│   └── comparison_panel.py
├── examples/
│   ├── dummy_data.py         # data dummy sesuai kontrak
│   └── ui_preview.py         # preview mandiri
├── docs/                     # panduan integrasi, demo, outline presentasi
├── assets/screenshots/
├── .streamlit/config.toml
├── requirements.txt
└── README.md
```

## Installation

```bash
git clone <url-repository>
cd scheduler-dashboard
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## How to Run

Preview komponen dengan data dummy:

```bash
streamlit run examples/ui_preview.py
```

Aplikasi utama:

```bash
streamlit run app.py
```

## Example Usage

1. Buka aplikasi dan muat contoh data.
2. Jalankan Greedy Earliest Finish Time.
3. Periksa Gantt chart dan panel alasan.
4. Geser slider langkah demi langkah.
5. Bandingkan algoritma di tab Perbandingan.

## Screenshots

Screenshot aplikasi belum tersedia. Akan ditambahkan ke `assets/screenshots/` setelah integrasi dengan `app.py` selesai.

## Team Contributions

| Anggota | Peran |
|---|---|
| Anggota 1 | Algorithm & Core Engineer: `core/`, unit test, CI |
| Anggota 2 | Input & Integration Engineer: `app.py`, `ui/input_panel.py`, deploy |
| Anggota 3 | Visualization & UX Engineer: `ui/timeline.py`, `ui/explanation_panel.py`, `ui/stats_panel.py`, `ui/comparison_panel.py`, dokumentasi, dan materi demo |

## Limitations

- Visualisasi konflik antarkegiatan belum ditampilkan secara khusus; konflik hanya terlihat dari kegiatan yang ditolak.
- Statistik sementara memakai perhitungan cadangan sampai `core/stats.py` terintegrasi.
- Data dummy di `examples/` hanya untuk preview dan tidak mewakili hasil algoritma nyata.
- Screenshot dan slide belum dibuat karena aplikasi utama belum terintegrasi.

## Future Development

- Garis penanda konflik pada Gantt chart.
- Mode gelap dan bahasa Inggris.
- Ekspor Gantt ke PNG dan hasil ke CSV.
