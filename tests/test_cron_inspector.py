from datetime import datetime

from ops_cron_inspector import CronSchedule, overlaps
from ops_cron_inspector.cli import main


def test_next_runs_daily():
    sched = CronSchedule("0 9 * * *")
    runs = sched.next_runs(datetime(2026, 1, 1, 0, 0), count=3)
    assert [r.day for r in runs] == [1, 2, 3]
    assert all(r.hour == 9 and r.minute == 0 for r in runs)


def test_steps_and_ranges():
    sched = CronSchedule("*/15 9-11 * * MON")
    assert sched.minutes == {0, 15, 30, 45}
    assert sched.hours == {9, 10, 11}
    assert 1 in sched.days_of_week
    assert "Mon" in sched.explain()


def test_overlap_detection():
    assert overlaps("0 9 * * *", "0 9 * * *", datetime(2026, 1, 1), days=2) == 2
    assert overlaps("0 9 * * *", "30 9 * * *", datetime(2026, 1, 1), days=2) == 0


def test_cli(capsys):
    assert main(["explain", "0 9 * * MON"]) == 0
    assert "Mon" in capsys.readouterr().out
    assert (
        main(["next", "0 9 * * *", "--count", "2", "--from", "2026-01-01T00:00:00", "--json"]) == 0
    )
