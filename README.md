# ops-cron-inspector

Cron parser, plain-English explainer, overlap detector, and timezone-aware next-N-runs CLI.
Built with Python for DevOps, observability, and release operations, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Cron expressions are write-only config. This inspector explains them in English, previews upcoming UTC runs, and detects schedules that collide minute-for-minute.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Explain a schedule:

```bash
ops-cron-inspector explain "*/15 9-11 * * MON"
```

3. Preview next runs:

```bash
ops-cron-inspector next "0 9 * * *" --count 5 --from 2026-01-01T00:00:00
```

## Architecture

Fields support `*`, ranges, steps, lists, and month/day names. Day matching follows cron semantics: when both day-of-month and day-of-week are restricted, either may match. Next-run scanning steps minute-by-minute (UTC-naive datetimes) with a one-year cap; overlap counts shared fire minutes over a horizon.

## Usage

```python
from ops_cron_inspector import CronSchedule

sched = CronSchedule("0 9 * * MON")
print(sched.explain())
print(sched.next_runs(start, count=3))
```

CLI commands: `explain EXPR`, `next EXPR [--count N] [--from ISO] [--json]`, and `overlap FIRST SECOND [--days N] [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
