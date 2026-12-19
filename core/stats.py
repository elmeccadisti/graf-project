from .models import ScheduleResult, Activity


def compute_stats(
    result: ScheduleResult,
    all_activities: list[Activity] | None = None,
) -> dict[str, int | float]:
    """
    Menghitung ringkasan statistik hasil penjadwalan:
    - total_activities: jumlah total kegiatan input
    - total_accepted: jumlah kegiatan diterima
    - total_rejected: jumlah kegiatan ditolak
    - total_used_minutes: total durasi kegiatan yang diterima (menit)
    - total_span_minutes: rentang waktu dari mulai paling awal hingga selesai paling akhir (menit)
    - utilization_pct: persentase utilisasi waktu (0.0 - 100.0)
    - total_rooms: jumlah ruangan/slot warna yang digunakan (1 untuk single-room, >=1 untuk multi-room)
    """
    combined = all_activities if all_activities is not None else (result.accepted + result.rejected)
    total_activities = len(combined)
    total_accepted = len(result.accepted)
    total_rejected = len(result.rejected)

    if total_activities == 0:
        return {
            "total_activities": 0,
            "total_accepted": 0,
            "total_rejected": 0,
            "total_used_minutes": 0,
            "total_span_minutes": 0,
            "utilization_pct": 0.0,
            "total_rooms": 0,
        }

    earliest_start = min(a.start for a in combined)
    latest_end = max(a.end for a in combined)
    total_span_minutes = max(0, latest_end - earliest_start)

    total_used_minutes = sum(a.duration for a in result.accepted)

    if result.rooms:
        total_rooms = max(result.rooms.values())
    else:
        total_rooms = 1 if total_accepted > 0 else 0

    denominator = total_span_minutes * max(1, total_rooms)
    if denominator > 0:
        utilization_pct = round((total_used_minutes / denominator) * 100, 2)
    else:
        utilization_pct = 0.0

    return {
        "total_activities": total_activities,
        "total_accepted": total_accepted,
        "total_rejected": total_rejected,
        "total_used_minutes": total_used_minutes,
        "total_span_minutes": total_span_minutes,
        "utilization_pct": utilization_pct,
        "total_rooms": total_rooms,
    }
