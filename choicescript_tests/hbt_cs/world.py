"""Reads the real game data (Godot slice + Python backend) so the tests follow the game,
not a copy of it. Read-only: nothing in the slice or the design doc is modified."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
TESTS_DIR = HERE.parent
REPO = TESTS_DIR.parent
SLICE = REPO / "godot_slice" / "scripts"

# Which part of the block each schedule spot belongs to. Jules is "in" one of these areas.
SPOT_AREA = {
    "cafe_counter": "cafe", "cafe_table": "cafe", "cafe_steps": "cafe",
    "bus_stop": "bus_stop", "bench": "bench",
    "laundry_counter": "laundromat", "washers": "laundromat",
    "landing": "landing", "noodle_bar": "noodle_bar", "arcade": "arcade",
    "east_edge": "offscreen", "west_edge": "offscreen",
    "on_bus": "on_bus",   # added to the slice later: Mara boards the last bus
}
HIDDEN_AREAS = {"offscreen", "on_bus"}
AREAS = ["apartment", "landing", "laundromat", "cafe", "bus_stop", "bench", "noodle_bar", "arcade"]
AREA_NAME = {
    "apartment": "the apartment above the laundromat", "landing": "the stair landing",
    "laundromat": "Harbor Coin Laundry", "cafe": "Cafe Row Coffee", "bus_stop": "the Cafe Row last-bus stop",
    "bench": "the bench on the block", "noodle_bar": "the noodle bar", "arcade": "the arcade",
}
# Found by role (new roster) or by the old name (older roster). Names with * are the slice's placeholders.
NPC_KEYS = {"mara": "mara", "laundry attendant": "attendant", "jogger": "jogger", "upstairs neighbor": "neighbor"}
ATHLETIC_HIGH = 60          # "athletic habits high enough" for the First Fall (test-model constant)

_ENTRY = re.compile(r'\[h\((\d+)(?:,\s*(\d+))?\),\s*"(\w+)",\s*"((?:[^"\\]|\\.)*)"\]')


@dataclass(frozen=True)
class Entry:
    minute: int
    spot: str
    line: str

    @property
    def area(self) -> str:
        return SPOT_AREA.get(self.spot, self.spot)


@dataclass(frozen=True)
class Npc:
    name: str
    key: str
    schedule: tuple
    raw_name: str = ""

    @property
    def role(self) -> str:
        return {"mara": "cafe worker", "attendant": "laundry attendant", "jogger": "jogger", "neighbor": "upstairs neighbor"}[self.key]

    @property
    def label(self) -> str:
        """Name for story text, e.g. 'Dot (laundry attendant)'."""
        return self.name if self.key == "mara" else f"{self.name} ({self.role})"

    def entry_at(self, minute: int) -> Entry:
        e = self.schedule[-1]
        for s in self.schedule:
            if minute >= s.minute:
                e = s
        return e

    def area_at(self, minute: int) -> str:
        return self.entry_at(minute).area


def clean_line(s: str) -> str:
    """Make a line safe for ChoiceScript text/strings (no double quotes, no markup chars)."""
    return s.replace('"', "'").replace("\\", "").replace("[", "(").replace("]", ")").replace("${", "$ {")


@lru_cache(maxsize=1)
def roster() -> tuple:
    src = (SLICE / "npc_roster.gd").read_text()
    out = []
    for block in src.split('{"name": ')[1:]:
        raw = re.match(r'"([^"]+)"', block).group(1)
        role = re.search(r'"role":\s*"([^"]+)"', block.split('"schedule"')[0])
        key = NPC_KEYS.get((role.group(1) if role else raw).lower()) or NPC_KEYS.get(raw.lower())
        if key is None:
            raise ValueError(f"don't know which NPC role {raw!r}/{role and role.group(1)!r} is; add it to NPC_KEYS")
        name = re.sub(r"\s*\(.*?\)|\*", "", raw).strip()   # 'Theo* (3A)' -> 'Theo'
        ents = tuple(Entry(int(m[1]) * 60 + int(m[2] or 0), m[3], m[4]) for m in _ENTRY.finditer(block))
        if not ents:
            raise ValueError(f"no schedule found for {raw}")
        out.append(Npc(name, key, ents, raw))
    return tuple(out)


def npc(key: str) -> Npc:
    return next(n for n in roster() if n.key == key)


@lru_cache(maxsize=1)
def spots() -> dict:
    """spot name -> hidden flag, from world_builder.gd"""
    src = (SLICE / "world_builder.gd").read_text()
    out = {}
    for m in re.finditer(r'add_spot\("(\w+)",(.*)\)\s*$', src, re.M):
        out[m[1]] = m[2].strip().endswith("true")
    return out


@lru_cache(maxsize=1)
def bus() -> dict:
    """Bus timetable parsed from the slice. A bus is AT THE STOP from its run minute until run+dwell (half-open),
    so `depart` is the first minute with no bus. Works with both layouts the slice has had
    (main.gd with a '# the last bus' append, and beats.gd with `const LAST_BUS`)."""
    src = "\n".join((SLICE / f).read_text() for f in ("beats.gd", "main.gd") if (SLICE / f).exists())
    m = re.search(r"range\((\d+) \* 60 \+ (\d+), (\d+) \* 60 \+ (\d+), (\d+)\)\s*:\s*\n\s*bus_runs\.append", src)
    if not m:
        raise ValueError("could not find the bus_runs range(...) loop in the slice; update hbt_cs/world.py bus()")
    first, stop_excl, step = int(m[1]) * 60 + int(m[2]), int(m[3]) * 60 + int(m[4]), int(m[5])
    m2 = re.search(r"const LAST_BUS\s*:?=\s*(\d+) \* 60 \+ (\d+)", src) or \
        re.search(r"bus_runs\.append\((\d+) \* 60 \+ (\d+)\)\s*#\s*the last bus", src)
    if not m2:
        raise ValueError("could not find the last bus time in the slice; update hbt_cs/world.py bus()")
    last = int(m2[1]) * 60 + int(m2[2])
    m3 = re.search(r"const DWELL\s*:?=\s*(\d+)", src)
    dwell = int(m3[1]) if m3 else 3
    regular = list(range(first, stop_excl, step))
    return {"first": first, "stop_excl": stop_excl, "step": step, "last": last, "dwell": dwell, "depart": last + dwell,
            "runs": regular + [last], "last_regular": max(regular)}


def bus_here(minute: int) -> bool:
    d = bus()["dwell"]
    return any(r <= minute < r + d for r in bus()["runs"])


@lru_cache(maxsize=1)
def intro_clock() -> list:
    """Moving Day cutscene: [(seconds, minute_of_day)] keyframes and Mara's caption seconds."""
    src = (SLICE / "intro.gd").read_text()
    m = re.search(r"clock\.minute = kf\(time, \[(.*?)\]\)\s*$", src, re.M)
    keys = [(float(a), float(b) * 60.0) for a, b in re.findall(r"\[([\d.]+), ([\d.]+) \* 60\.0\]", m[1])]
    lines = [(float(a), float(b), who) for a, b, who in re.findall(r'\[([\d.]+), ([\d.]+), "([A-Z ]+)",', src)]
    return [keys, lines]


def intro_minute_at(sec: float) -> float:
    keys = intro_clock()[0]
    if sec <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= sec <= t1:
            return v0 + (v1 - v0) * (sec - t0) / (t1 - t0)
    return keys[-1][1]


def backend():
    """Import the real Python backend (campus_os, labs). Stdlib only."""
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from campus_os import transit
    from labs import last_bus_lab
    return transit, last_bus_lab


def hhmm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"
