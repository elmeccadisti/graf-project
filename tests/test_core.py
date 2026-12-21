
import pytest

from core.models import Activity, ScheduleResult
from core.algorithms import (
    greedy_earliest_finish,
    greedy_earliest_start,
    greedy_shortest_duration,
    interval_partitioning,
    welsh_powell_coloring,
    build_conflict_graph,
)
from core.explainer import format_minutes
from core.stats import compute_stats


def to_min(hhmm: str) -> int:
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m


def test_activity_validation():
    with pytest.raises(ValueError):
        Activity(name="", start=540, end=600)

    with pytest.raises(ValueError):
        Activity(name="   ", start=540, end=600)

    with pytest.raises(ValueError):
        Activity(name="Invalid", start=600, end=600)

    with pytest.raises(ValueError):
        Activity(name="Invalid2", start=660, end=600)


def test_empty_activities():
    for algo in [
        greedy_earliest_finish,
        greedy_earliest_start,
        greedy_shortest_duration,
        interval_partitioning,
        welsh_powell_coloring,
    ]:
        res = algo([])

        assert isinstance(res, ScheduleResult)
        assert res.accepted == []
        assert res.rejected == []
        assert res.steps == []

        stats = compute_stats(res)
        assert stats["total_accepted"] == 0
        assert stats["utilization_pct"] == 0.0


def test_single_activity():
    acts = [
        Activity("Kuliah Graf", to_min("08:00"), to_min("10:00"))
    ]

    res = greedy_earliest_finish(acts)

    assert [a.name for a in res.accepted] == ["Kuliah Graf"]
    assert res.rejected == []
    assert len(res.steps) == 1
    assert res.steps[0].decision == "accepted"
    assert "belum ada kegiatan terpilih" in res.steps[0].reason

    stats = compute_stats(res)

    assert stats["total_accepted"] == 1
    assert stats["total_rejected"] == 0
    assert stats["total_used_minutes"] == 120
    assert stats["utilization_pct"] == 100.0


def test_touching_activities_no_conflict():
    """Kegiatan yang selesai 10:00 dan mulai 10:00 tidak bentrok."""

    acts = [
        Activity("Sesi 1", to_min("08:00"), to_min("10:00")),
        Activity("Sesi 2", to_min("10:00"), to_min("11:30")),
        Activity("Sesi 3", to_min("11:30"), to_min("13:00")),
    ]

    res = greedy_earliest_finish(acts)

    assert [a.name for a in res.accepted] == [
        "Sesi 1",
        "Sesi 2",
        "Sesi 3",
    ]
    assert res.rejected == []

    stats = compute_stats(res)
    assert stats["utilization_pct"] == 100.0


def test_all_conflicting():
    acts = [
        Activity("A", to_min("09:00"), to_min("11:00")),
        Activity("B", to_min("09:30"), to_min("11:30")),
        Activity("C", to_min("08:30"), to_min("12:00")),
    ]

    res = greedy_earliest_finish(acts)

    assert [a.name for a in res.accepted] == ["A"]
    assert [a.name for a in res.rejected] == ["B", "C"]
    assert all(s.decision == "rejected" for s in res.steps[1:])


def test_tie_breaking_same_end_time():
    """Jika waktu selesai sama, pilih mulai lebih awal, lalu urut nama."""

    acts = [
        Activity("Zebra", to_min("08:00"), to_min("10:00")),
        Activity("Alpha", to_min("08:00"), to_min("10:00")),
        Activity("EarlyStart", to_min("07:30"), to_min("10:00")),
    ]

    res = greedy_earliest_finish(acts)

    assert [a.name for a in res.accepted] == ["EarlyStart"]
    assert [a.name for a in res.rejected] == ["Alpha", "Zebra"]


def test_trap_dataset_eft_vs_est_vs_sdf():
    """
    Dataset jebakan untuk membandingkan tiga algoritma.

    Long_Early:
        07:30 - 12:00

    Short_Middle:
        09:45 - 10:15

    Sub_1:
        08:00 - 10:00

    Sub_2:
        10:00 - 12:00

    EFT memilih Sub_1 dan Sub_2.
    EST memilih Long_Early.
    SDF memilih Short_Middle.
    """

    acts = [
        Activity("Long_Early", to_min("07:30"), to_min("12:00")),
        Activity("Short_Middle", to_min("09:45"), to_min("10:15")),
        Activity("Sub_1", to_min("08:00"), to_min("10:00")),
        Activity("Sub_2", to_min("10:00"), to_min("12:00")),
    ]

    eft = greedy_earliest_finish(acts)
    est = greedy_earliest_start(acts)
    sdf = greedy_shortest_duration(acts)

    assert [a.name for a in eft.accepted] == ["Sub_1", "Sub_2"]
    assert len(eft.accepted) == 2

    assert [a.name for a in est.accepted] == ["Long_Early"]
    assert len(est.accepted) == 1

    assert [a.name for a in sdf.accepted] == ["Short_Middle"]
    assert len(sdf.accepted) == 1


def test_interval_partitioning_and_welsh_powell():
    """Menguji penjadwalan multi-ruangan dan pewarnaan graf konflik."""

    acts = [
        Activity("A", to_min("08:00"), to_min("10:00")),
        Activity("B", to_min("09:00"), to_min("11:00")),
        Activity("C", to_min("09:30"), to_min("12:00")),
        Activity("D", to_min("10:00"), to_min("11:30")),
    ]

    ip_res = interval_partitioning(acts)

    assert len(ip_res.accepted) == 4
    assert ip_res.rejected == []
    assert ip_res.rooms is not None
    assert max(ip_res.rooms.values()) == 3

    wp_res = welsh_powell_coloring(acts)

    assert len(wp_res.accepted) == 4
    assert wp_res.rooms is not None
    assert max(wp_res.rooms.values()) == 3

    adj = build_conflict_graph(acts)

    for act_name, neighbors in adj.items():
        for nb in neighbors:
            assert ip_res.rooms[act_name] != ip_res.rooms[nb]
            assert wp_res.rooms[act_name] != wp_res.rooms[nb]


def test_format_minutes():
    assert format_minutes(0) == "00:00"
    assert format_minutes(570) == "09:30"
    assert format_minutes(825) == "13:45"
