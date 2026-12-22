from .models import Activity


def format_minutes(minutes: int) -> str:
    """Konversi jumlah menit sejak 00:00 menjadi format jam HH:MM."""
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def explain_accept(
    activity: Activity,
    last_accepted: Activity | None,
    criterion: str = "selesai paling awal",
) -> str:
    """Membuat teks alasan ketika suatu kegiatan diterima."""
    start_str = format_minutes(activity.start)
    end_str = format_minutes(activity.end)
    dur = activity.duration

    if last_accepted is None:
        return (
            f"Kegiatan '{activity.name}' ({start_str}-{end_str}, durasi {dur} menit) dipilih "
            f"karena memiliki kriteria {criterion} dan belum ada kegiatan terpilih sebelumnya."
        )

    last_end_str = format_minutes(last_accepted.end)
    return (
        f"Kegiatan '{activity.name}' ({start_str}-{end_str}, durasi {dur} menit) dipilih "
        f"karena memiliki kriteria {criterion} dan tidak bentrok "
        f"(mulai {start_str} >= {last_end_str}, waktu selesai '{last_accepted.name}')."
    )


def explain_reject(
    activity: Activity,
    conflicting_activity: Activity,
    criterion: str = "selesai paling awal",
) -> str:
    """Membuat teks alasan ketika suatu kegiatan ditolak karena bentrok."""
    start_str = format_minutes(activity.start)
    end_str = format_minutes(activity.end)
    conf_start_str = format_minutes(conflicting_activity.start)
    conf_end_str = format_minutes(conflicting_activity.end)

    return (
        f"Kegiatan '{activity.name}' ({start_str}-{end_str}) ditolak karena bentrok dengan "
        f"'{conflicting_activity.name}' ({conf_start_str}-{conf_end_str}): "
        f"mulai {start_str} < {conf_end_str}."
    )


def explain_room_assignment(
    activity: Activity,
    room_number: int,
    busy_rooms_info: list[tuple[int, Activity]],
    is_graph_coloring: bool = False,
) -> str:
    """Membuat teks alasan penempatan ruangan/slot warna (Interval Partitioning / Welsh-Powell)."""
    start_str = format_minutes(activity.start)
    end_str = format_minutes(activity.end)
    label = "slot/warna" if is_graph_coloring else "Ruang"

    if not busy_rooms_info:
        return (
            f"Kegiatan '{activity.name}' ({start_str}-{end_str}) ditempatkan di {label} {room_number} "
            f"karena tidak ada kegiatan bentrok yang sudah ditempatkan."
        )

    conflicts_desc = ", ".join(
        f"{label} {r} dipakai '{act.name}' ({format_minutes(act.start)}-{format_minutes(act.end)})"
        for r, act in busy_rooms_info
    )
    return (
        f"Kegiatan '{activity.name}' ({start_str}-{end_str}) ditempatkan di {label} {room_number} "
        f"(tidak bentrok di {label} ini; {label} lain yang terpakai: {conflicts_desc})."
    )
