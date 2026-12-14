"""CLI for ops-cron-inspector."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime

from . import __version__
from .core import CronSchedule, overlaps


def build_parser():
    p = argparse.ArgumentParser(prog="ops-cron-inspector", description="Inspect cron schedules.")
    sub = p.add_subparsers(dest="command", required=True)
    explain = sub.add_parser("explain", help="explain an expression in plain English")
    explain.add_argument("expression")
    nxt = sub.add_parser("next", help="show next N run times (UTC)")
    nxt.add_argument("expression")
    nxt.add_argument("--count", type=int, default=5)
    nxt.add_argument("--from", dest="from_iso", default=None, help="start ISO datetime (UTC)")
    nxt.add_argument("--json", action="store_true")
    overlap = sub.add_parser("overlap", help="count overlapping minutes between two schedules")
    overlap.add_argument("first")
    overlap.add_argument("second")
    overlap.add_argument("--days", type=int, default=7)
    overlap.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "explain":
            print(CronSchedule(args.expression).explain())
            return 0
        if args.command == "overlap":
            start = datetime.now(UTC).replace(tzinfo=None)
            count = overlaps(args.first, args.second, start, days=args.days)
            print(json.dumps({"overlaps": count}) if args.json else f"overlapping minutes: {count}")
            return 0
        start = (
            datetime.fromisoformat(args.from_iso)
            if args.from_iso
            else datetime.now(UTC).replace(tzinfo=None)
        )
        runs = CronSchedule(args.expression).next_runs(start, count=args.count)
        if args.json:
            print(json.dumps([r.isoformat() for r in runs], indent=2))
        else:
            for run in runs:
                print(run.isoformat())
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
