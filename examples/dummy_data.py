"""Data dummy yang mengikuti kontrak resmi (Activity, Step, ScheduleResult).

PERINGATAN: hasil di sini ditulis tangan untuk keperluan preview dan debugging.
Bukan output algoritma nyata dan tidak boleh diklaim sebagai hasil penjadwalan.
"""
from __future__ import annotations

from dataclasses import dataclass, field

try:
    from core.models import Activity, ScheduleResult, Step  # kontrak resmi Anggota 1
except ImportError:  # fallback identik dengan kontrak, dipakai sebelum core/ tersedia
    @dataclass
    class Activity:
        name: str
        start: int
        end: int
        weight: int = 1

    @dataclass
    class Step:
        activity: Activity
        decision: str
        reason: str

    @dataclass
    class ScheduleResult:
        algorithm: str
        accepted: list[Activity]
        rejected: list[Activity]
        steps: list[Step]
        rooms: dict[str, int] | None = None


RAPAT = Activity("Rapat Pagi", 480, 540)           # 08:00–09:00
KELAS = Activity("Kelas Bahasa", 510, 600)         # 08:30–10:00
KONSUL = Activity("Konsultasi", 600, 630)          # 10:00–10:30
WORKSHOP = Activity("Workshop Desain", 540, 690)   # 09:00–11:30
SEMINAR = Activity("Seminar Data", 600, 720)       # 10:00–12:00
REVIEW = Activity("Review Kode", 690, 750)         # 11:30–12:30
MAKAN = Activity("Makan Siang", 720, 780)          # 12:00–13:00
PRESENTASI = Activity("Presentasi Tim", 780, 870)  # 13:00–14:30

DUMMY_ACTIVITIES = [RAPAT, KELAS, KONSUL, WORKSHOP, SEMINAR, REVIEW, MAKAN, PRESENTASI]


def dummy_eft_result() -> ScheduleResult:
    """Contoh hasil 'Greedy Earliest Finish' (dummy)."""
    steps = [
        Step(RAPAT, "accepted", "Dipilih karena selesai paling awal (09:00) dan belum ada kegiatan terpilih."),
        Step(KELAS, "rejected", "Ditolak karena mulai 08:30, sebelum Rapat Pagi selesai (09:00)."),
        Step(KONSUL, "accepted", "Dipilih karena mulai 10:00 setelah Rapat Pagi selesai, dan selesai paling awal di antara sisa kegiatan."),
        Step(WORKSHOP, "rejected", "Ditolak karena mulai 09:00, sebelum Konsultasi selesai (10:30)."),
        Step(SEMINAR, "rejected", "Ditolak karena mulai 10:00, sebelum Konsultasi selesai (10:30)."),
        Step(REVIEW, "accepted", "Dipilih karena mulai 11:30 setelah Konsultasi selesai dan selesai 12:30 paling awal."),
        Step(MAKAN, "rejected", "Ditolak karena mulai 12:00, sebelum Review Kode selesai (12:30)."),
        Step(PRESENTASI, "accepted", "Dipilih karena mulai 13:00 setelah Review Kode selesai (12:30)."),
    ]
    return ScheduleResult(
        algorithm="Greedy Earliest Finish Time",
        accepted=[RAPAT, KONSUL, REVIEW, PRESENTASI],
        rejected=[KELAS, WORKSHOP, SEMINAR, MAKAN],
        steps=steps,
        rooms=None,
    )


def dummy_earliest_start_result() -> ScheduleResult:
    """Dummy 'Earliest Start First' untuk panel perbandingan (tanpa langkah)."""
    return ScheduleResult(
        algorithm="Earliest Start First",
        accepted=[RAPAT, WORKSHOP, REVIEW, PRESENTASI],
        rejected=[KELAS, KONSUL, SEMINAR, MAKAN],
        steps=[],
    )


def dummy_shortest_duration_result() -> ScheduleResult:
    """Dummy 'Shortest Duration First' untuk panel perbandingan (tanpa langkah)."""
    return ScheduleResult(
        algorithm="Shortest Duration First",
        accepted=[KONSUL, RAPAT, MAKAN, PRESENTASI],
        rejected=[KELAS, REVIEW, SEMINAR, WORKSHOP],
        steps=[],
    )


def dummy_comparison() -> dict:
    eft = dummy_eft_result()
    return {
        eft.algorithm: eft,
        "Earliest Start First": dummy_earliest_start_result(),
        "Shortest Duration First": dummy_shortest_duration_result(),
    }
