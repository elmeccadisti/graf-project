from dataclasses import dataclass, field


@dataclass
class Activity:
    """Representasi satu kegiatan/simpul dalam masalah penjadwalan."""
    name: str
    start: int          # menit sejak 00:00 (misal 09:30 -> 570)
    end: int            # menit sejak 00:00
    weight: int = 1     # bobot/prioritas (opsional)

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Nama kegiatan tidak boleh kosong.")
        self.name = self.name.strip()
        if self.end <= self.start:
            raise ValueError(
                f"Waktu selesai ({self.end}) harus lebih besar dari waktu mulai ({self.start}) "
                f"untuk kegiatan '{self.name}'."
            )

    @property
    def duration(self) -> int:
        """Durasi kegiatan dalam menit."""
        return self.end - self.start

    def conflicts_with(self, other: "Activity") -> bool:
        """
        Dua kegiatan bentrok jika interval waktunya saling beririsan secara ketat.
        Kegiatan yang menempel tepat (misal selesai 10:00 dan mulai 10:00) TIDAK bentrok.
        """
        return not (self.end <= other.start or other.end <= self.start)


@dataclass
class Step:
    """Catatan keputusan pada setiap langkah eksekusi algoritma."""
    activity: Activity
    decision: str       # "accepted" | "rejected"
    reason: str         # teks penjelasan alasan keputusan


@dataclass
class ScheduleResult:
    """Hasil akhir eksekusi algoritma penjadwalan sesuai kontrak data tim."""
    algorithm: str
    accepted: list[Activity] = field(default_factory=list)
    rejected: list[Activity] = field(default_factory=list)
    steps: list[Step] = field(default_factory=list)
    rooms: dict[str, int] | None = None   # pemetaan nama_kegiatan -> nomor_ruangan/slot (1-indexed)
