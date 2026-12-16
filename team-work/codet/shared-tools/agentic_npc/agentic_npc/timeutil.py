"""Game-clock helpers. Minutes are minutes after midnight; days are 1-based."""
from __future__ import annotations

import re
from typing import Tuple

WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
_HHMM = re.compile(r"^([01][0-9]|2[0-3]):([0-5][0-9])$")
_DTIME = re.compile(r"^D([1-9][0-9]{0,2}) ([01][0-9]|2[0-3]):([0-5][0-9])$")


def parse_hhmm(s: str) -> int:
    m = _HHMM.match(s or "")
    if not m:
        raise ValueError(f"bad time {s!r}; expected HH:MM (00:00-23:59)")
    return int(m.group(1)) * 60 + int(m.group(2))


def parse_dtime(s: str) -> Tuple[int, int]:
    """'D2 14:30' -> (2, 870)."""
    m = _DTIME.match((s or "").strip())
    if not m:
        raise ValueError(f"bad day-time {s!r}; expected like 'D1 14:30'")
    return int(m.group(1)), int(m.group(2)) * 60 + int(m.group(3))


def fmt(day: int, minute: int) -> str:
    return f"D{day} {minute // 60:02d}:{minute % 60:02d}"


def fmt_hhmm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def in_window(minute: int, start: int, end: int) -> bool:
    """[start, end) window that may wrap past midnight. start == end means all day."""
    if start == end:
        return True
    if start < end:
        return start <= minute < end
    return minute >= start or minute < end


def weekday(start_weekday: str, day: int) -> str:
    return WEEKDAYS[(WEEKDAYS.index(start_weekday) + day - 1) % 7]
