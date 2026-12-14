"""Cron parsing, English explanation, next-N runs, and overlap detection."""

from __future__ import annotations

from datetime import timedelta

FIELD_INFO = [
    ("minute", 0, 59),
    ("hour", 0, 23),
    ("day of month", 1, 31),
    ("month", 1, 12),
    ("day of week", 0, 6),
]
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DOW_NAMES = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def _parse_field(expr, low, high, names=None):
    values = set()
    for part in str(expr).split(","):
        step = 1
        base = part
        if "/" in part:
            base, step_text = part.split("/", 1)
            step = int(step_text)
            if step <= 0:
                raise ValueError(f"invalid step in {expr}")
        if base == "*":
            start, end = low, high
        elif "-" in base:
            left, right = base.split("-", 1)
            start = _to_int(left, names, low)
            end = _to_int(right, names, high)
        else:
            start = end = _to_int(base, names, low)
            if "/" in part:
                end = high
        if start < low or end > high or start > end:
            raise ValueError(f"value out of range [{low}-{high}]: {expr}")
        values.update(range(start, end + 1, step))
    return values


def _to_int(token, names, fallback_low):
    token = token.strip()
    if names:
        upper = token.upper()
        for index, name in enumerate(names):
            if upper == name.upper()[:3]:
                return index
    return int(token)


class CronSchedule:
    def __init__(self, expression):
        fields = str(expression).strip().split()
        if len(fields) != 5:
            raise ValueError("cron expression must have 5 fields")
        self.expression = " ".join(fields)
        self.minutes = _parse_field(fields[0], 0, 59)
        self.hours = _parse_field(fields[1], 0, 23)
        self.days_of_month = _parse_field(fields[2], 1, 31)
        self.months = _parse_field(fields[3], 1, 12, MONTH_NAMES)
        self.days_of_week = _parse_field(fields[4], 0, 6, DOW_NAMES)
        self.dom_restricted = fields[2] != "*"
        self.dow_restricted = fields[4] != "*"

    def matches(self, moment):
        if moment.minute not in self.minutes or moment.hour not in self.hours:
            return False
        if moment.month not in self.months:
            return False
        dom_ok = moment.day in self.days_of_month
        dow_ok = self._cron_dow(moment) in self.days_of_week
        if self.dom_restricted and self.dow_restricted:
            return dom_ok or dow_ok
        if self.dom_restricted:
            return dom_ok
        if self.dow_restricted:
            return dow_ok
        return True

    @staticmethod
    def _cron_dow(moment):
        return (moment.weekday() + 1) % 7

    def next_runs(self, start, count=5):
        cursor = start.replace(second=0, microsecond=0) + timedelta(minutes=1)
        out = []
        for _ in range(366 * 24 * 60):
            if self.matches(cursor):
                out.append(cursor)
                if len(out) >= count:
                    return out
            cursor += timedelta(minutes=1)
        return out

    def explain(self):
        return (
            f"At minute {self._describe(sorted(self.minutes), 0, 59)}, "
            f"hour {self._describe(sorted(self.hours), 0, 23)}, "
            f"on day-of-month {self._describe(sorted(self.days_of_month), 1, 31)}, "
            f"in months {self._describe(sorted(self.months), 1, 12)}, "
            f"on days-of-week {self._describe(sorted(self.days_of_week), 0, 6, DOW_NAMES)}."
        )

    @staticmethod
    def _describe(values, low, high, names=None):
        if len(values) == high - low + 1:
            return "any"
        labels = [names[v] if names and v < len(names) else str(v) for v in values]
        return ",".join(labels)


def overlaps(first, second, start, days=7):
    first_sched = first if isinstance(first, CronSchedule) else CronSchedule(first)
    second_sched = second if isinstance(second, CronSchedule) else CronSchedule(second)
    horizon = start + timedelta(days=days)
    cursor = start.replace(second=0, microsecond=0)
    hits = 0
    while cursor <= horizon:
        if first_sched.matches(cursor) and second_sched.matches(cursor):
            hits += 1
        cursor += timedelta(minutes=1)
    return hits


def parse(expression):
    return CronSchedule(expression)
