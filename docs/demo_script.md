# Skrip Demo (± 8 menit)

1. **Buka dashboard.** Perkenalkan tujuan: menjadwalkan kegiatan agar tidak bentrok dengan pendekatan greedy.
2. **Tampilan awal.** Tunjukkan empty state "Belum ada jadwal" dan jelaskan bahwa contoh data bisa dimuat dengan satu klik.
3. **Muat contoh kegiatan.** Gunakan tombol Load Contoh Data (Anggota 2).
4. **Jalankan algoritma.** Pilih Greedy Earliest Finish Time, lalu klik jalankan.
5. **Gantt chart.** Jelaskan hijau (diterima) dan merah (ditolak). Arahkan kursor ke satu kegiatan untuk menunjukkan tooltip jam mulai, jam selesai, durasi, dan status.
6. **Diterima vs ditolak.** Ambil satu kegiatan yang ditolak dan jelaskan mengapa ia bentrok.
7. **Panel alasan.** Tunjukkan Riwayat Keputusan; setiap kartu menjelaskan keputusan.
8. **Step-by-step.** Geser slider "Langkah ke-n" dari 1 ke akhir. Tunjukkan Gantt yang tumbuh satu kegiatan per langkah.
9. **Statistik.** Tunjukkan empat metrik, donut diterima vs ditolak, dan gauge utilisasi. Jelaskan rumus utilisasi: durasi terpakai dibagi rentang waktu total.
10. **Perbandingan algoritma.** Tampilkan tabel dan bar chart. Tekankan bahwa hasilnya bergantung pada dataset dan jangan mengklaim satu algoritma selalu terbaik.
11. **Kesimpulan.** Greedy EFT efisien untuk memaksimalkan jumlah kegiatan pada data ini; algoritma pembanding membantu menunjukkan batasannya.

Cadangan: jika jaringan bermasalah, jalankan `streamlit run examples/ui_preview.py` secara lokal.
