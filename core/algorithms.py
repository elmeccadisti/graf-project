import heapq
from .models import Activity, Step, ScheduleResult
from .explainer import explain_accept, explain_reject, explain_room_assignment


def _validate_activities(activities: list[Activity]) -> list[Activity]:
    """Memastikan tidak ada duplikasi nama kegiatan dan mengembalikan salinan list."""
    seen: set[str] = set()
    for act in activities:
        if act.name in seen:
            raise ValueError(f"Nama kegiatan duplikat ditemukan: '{act.name}'.")
        seen.add(act.name)
    return list(activities)


def greedy_earliest_finish(activities: list[Activity]) -> ScheduleResult:
    """
    Algoritma Greedy Earliest Finish Time (EFT) - Optimal untuk Activity Selection (1 ruangan).
    Aturan pengurutan:
    1. Waktu selesai (end) paling awal
    2. Tie-break: waktu mulai (start) paling awal
    3. Tie-break: urutan alfabetis nama (name)
    """
    validated = _validate_activities(activities)
    if not validated:
        return ScheduleResult(
            algorithm="Greedy - Earliest Finish Time (EFT)",
            accepted=[],
            rejected=[],
            steps=[],
        )

    sorted_acts = sorted(validated, key=lambda a: (a.end, a.start, a.name))
    accepted: list[Activity] = []
    rejected: list[Activity] = []
    steps: list[Step] = []
    last_accepted: Activity | None = None

    for act in sorted_acts:
        if last_accepted is None or act.start >= last_accepted.end:
            reason = explain_accept(act, last_accepted, criterion="selesai paling awal")
            accepted.append(act)
            steps.append(Step(activity=act, decision="accepted", reason=reason))
            last_accepted = act
        else:
            reason = explain_reject(act, last_accepted, criterion="selesai paling awal")
            rejected.append(act)
            steps.append(Step(activity=act, decision="rejected", reason=reason))

    return ScheduleResult(
        algorithm="Greedy - Earliest Finish Time (EFT)",
        accepted=accepted,
        rejected=rejected,
        steps=steps,
    )


def greedy_earliest_start(activities: list[Activity]) -> ScheduleResult:
    """
    Algoritma pembanding: Greedy Earliest Start Time (EST).
    Memilih kegiatan yang mulai paling awal terlebih dahulu (tidak selalu optimal).
    """
    validated = _validate_activities(activities)
    if not validated:
        return ScheduleResult(
            algorithm="Greedy - Earliest Start Time (EST)",
            accepted=[],
            rejected=[],
            steps=[],
        )

    sorted_acts = sorted(validated, key=lambda a: (a.start, a.end, a.name))
    accepted: list[Activity] = []
    rejected: list[Activity] = []
    steps: list[Step] = []
    last_accepted: Activity | None = None

    for act in sorted_acts:
        if last_accepted is None or act.start >= last_accepted.end:
            reason = explain_accept(act, last_accepted, criterion="mulai paling awal")
            accepted.append(act)
            steps.append(Step(activity=act, decision="accepted", reason=reason))
            last_accepted = act
        else:
            reason = explain_reject(act, last_accepted, criterion="mulai paling awal")
            rejected.append(act)
            steps.append(Step(activity=act, decision="rejected", reason=reason))

    return ScheduleResult(
        algorithm="Greedy - Earliest Start Time (EST)",
        accepted=accepted,
        rejected=rejected,
        steps=steps,
    )


def greedy_shortest_duration(activities: list[Activity]) -> ScheduleResult:
    """
    Algoritma pembanding: Greedy Shortest Duration First (SDF).
    Memilih kegiatan dengan durasi tersingkat terlebih dahulu (tidak selalu optimal).
    """
    validated = _validate_activities(activities)
    if not validated:
        return ScheduleResult(
            algorithm="Greedy - Shortest Duration First (SDF)",
            accepted=[],
            rejected=[],
            steps=[],
        )

    sorted_acts = sorted(validated, key=lambda a: (a.duration, a.end, a.start, a.name))
    accepted: list[Activity] = []
    rejected: list[Activity] = []
    steps: list[Step] = []

    for act in sorted_acts:
        conflict = next((sel for sel in accepted if act.conflicts_with(sel)), None)
        if conflict is None:
            # Cari kegiatan terpilih yang selesai tepat sebelum act dimulai untuk penjelasan
            prev_acts = [sel for sel in accepted if sel.end <= act.start]
            last_before = max(prev_acts, key=lambda a: a.end) if prev_acts else None
            reason = explain_accept(act, last_before, criterion="durasi tersingkat")
            if last_before is None and accepted:
                reason = (f"Kegiatan '{act.name}' dipilih karena tidak bentrok dengan "
                          "kegiatan yang sudah terpilih.")
            accepted.append(act)
            steps.append(Step(activity=act, decision="accepted", reason=reason))
        else:
            reason = explain_reject(act, conflict, criterion="durasi tersingkat")
            rejected.append(act)
            steps.append(Step(activity=act, decision="rejected", reason=reason))

    # Urutkan accepted secara kronologis agar rapi di timeline
    accepted_chronological = sorted(accepted, key=lambda a: (a.start, a.end, a.name))

    return ScheduleResult(
        algorithm="Greedy - Shortest Duration First (SDF)",
        accepted=accepted_chronological,
        rejected=rejected,
        steps=steps,
    )


def interval_partitioning(activities: list[Activity]) -> ScheduleResult:
    """
    Algoritma Greedy Interval Partitioning (Penjadwalan Multi-Ruangan / Pewarnaan Graf Interval).
    Semua kegiatan diterima dan dialokasikan ke ruangan/slot minimum tanpa bentrok.
    Diurutkan berdasarkan waktu mulai paling awal (start), lalu dialokasikan ke ruangan
    dengan waktu selesai paling awal yang tersedia (min-heap).
    """
    validated = _validate_activities(activities)
    if not validated:
        return ScheduleResult(
            algorithm="Greedy - Interval Partitioning (Multi-Ruangan)",
            accepted=[],
            rejected=[],
            steps=[],
            rooms={},
        )

    sorted_acts = sorted(validated, key=lambda a: (a.start, a.end, a.name))
    # Heap menyimpan tuple: (waktu_selesai_terakhir_di_ruangan, nomor_ruangan, aktivitas_terakhir)
    room_heap: list[tuple[int, int, Activity]] = []
    rooms: dict[str, int] = {}
    steps: list[Step] = []
    next_room_id = 1

    for act in sorted_acts:
        if room_heap and room_heap[0][0] <= act.start:
            _, room_id, _ = heapq.heappop(room_heap)
            busy_info = [(r_id, last_act) for end, r_id, last_act in sorted(room_heap, key=lambda x: x[1]) if end > act.start]
            heapq.heappush(room_heap, (act.end, room_id, act))
            rooms[act.name] = room_id
            reason = explain_room_assignment(act, room_id, busy_info, is_graph_coloring=False)
            steps.append(Step(activity=act, decision="accepted", reason=reason))
        else:
            room_id = next_room_id
            next_room_id += 1
            busy_info = [(r_id, last_act) for end, r_id, last_act in sorted(room_heap, key=lambda x: x[1]) if end > act.start]
            heapq.heappush(room_heap, (act.end, room_id, act))
            rooms[act.name] = room_id
            reason = explain_room_assignment(act, room_id, busy_info, is_graph_coloring=False)
            steps.append(Step(activity=act, decision="accepted", reason=reason))

    return ScheduleResult(
        algorithm="Greedy - Interval Partitioning (Multi-Ruangan)",
        accepted=sorted_acts,
        rejected=[],
        steps=steps,
        rooms=rooms,
    )


def build_conflict_graph(activities: list[Activity]) -> dict[str, set[str]]:
    """
    Membangun Graf Konflik G = (V, E) sesuai materi Aplikasi Teori Graf:
    - Simpul (V): setiap kegiatan
    - Sisi (E): ditarik antara dua kegiatan yang interval waktunya saling bentrok
    """
    adj: dict[str, set[str]] = {act.name: set() for act in activities}
    n = len(activities)
    for i in range(n):
        for j in range(i + 1, n):
            if activities[i].conflicts_with(activities[j]):
                adj[activities[i].name].add(activities[j].name)
                adj[activities[j].name].add(activities[i].name)
    return adj


def pewarnaan_graf_greedy(activities: list[Activity]) -> ScheduleResult:
    """
    Pewarnaan graf greedy dengan satu warna ("Diterima").
    Simpul = kegiatan, sisi = bentrok. Simpul diproses menurut prioritas, lalu
    jam selesai. Simpul diterima jika tidak ada tetangga yang sudah diterima.
    """
    validated = _validate_activities(activities)
    graf = build_conflict_graph(validated)
    diterima: dict[str, Activity] = {}
    rejected: list[Activity] = []
    steps: list[Step] = []

    for act in sorted(validated, key=lambda a: (-a.weight, a.end, a.start, a.name)):
        bentrok = sorted(graf[act.name] & diterima.keys())
        if bentrok:
            rejected.append(act)
            alasan = f"'{act.name}' ditolak karena bentrok dengan '{bentrok[0]}'."
            steps.append(Step(activity=act, decision="rejected", reason=alasan))
        else:
            diterima[act.name] = act
            alasan = f"'{act.name}' diterima karena tidak bentrok dengan kegiatan yang sudah diterima."
            steps.append(Step(activity=act, decision="accepted", reason=alasan))

    return ScheduleResult(
        algorithm="Pewarnaan Graf Greedy",
        accepted=sorted(diterima.values(), key=lambda a: (a.start, a.end, a.name)),
        rejected=rejected,
        steps=steps,
    )


def welsh_powell_coloring(activities: list[Activity]) -> ScheduleResult:
    """
    Algoritma Pewarnaan Graf Greedy (Welsh-Powell) sesuai materi Aplikasi Teori Graf:
    1. Bangun graf konflik (simpul = kegiatan, sisi = bentrok jadwal).
    2. Urutkan simpul berdasarkan derajat terbesar (paling banyak konflik),
       tie-break dengan waktu mulai paling awal dan nama.
    3. Beri nomor slot/warna terkecil (1, 2, 3, ...) yang belum dipakai oleh tetangganya.
    """
    validated = _validate_activities(activities)
    if not validated:
        return ScheduleResult(
            algorithm="Greedy - Pewarnaan Graf (Welsh-Powell)",
            accepted=[],
            rejected=[],
            steps=[],
            rooms={},
        )

    adj = build_conflict_graph(validated)
    act_map = {act.name: act for act in validated}

    # Urutkan derajat terbesar (descending), lalu start (ascending), lalu name (ascending)
    sorted_acts = sorted(
        validated,
        key=lambda a: (-len(adj[a.name]), a.start, a.end, a.name),
    )

    rooms: dict[str, int] = {}
    steps: list[Step] = []

    for act in sorted_acts:
        neighbor_colors: dict[int, Activity] = {}
        for neighbor_name in adj[act.name]:
            if neighbor_name in rooms:
                color = rooms[neighbor_name]
                if color not in neighbor_colors:
                    neighbor_colors[color] = act_map[neighbor_name]

        # Pilih warna/slot terkecil >= 1 yang belum dipakai tetangga
        chosen_color = 1
        while chosen_color in neighbor_colors:
            chosen_color += 1

        rooms[act.name] = chosen_color
        busy_info = sorted(neighbor_colors.items(), key=lambda x: x[0])
        reason = explain_room_assignment(act, chosen_color, busy_info, is_graph_coloring=True)
        steps.append(Step(activity=act, decision="accepted", reason=reason))

    accepted_chronological = sorted(validated, key=lambda a: (a.start, a.end, a.name))

    return ScheduleResult(
        algorithm="Greedy - Pewarnaan Graf (Welsh-Powell)",
        accepted=accepted_chronological,
        rejected=[],
        steps=steps,
        rooms=rooms,
    )
