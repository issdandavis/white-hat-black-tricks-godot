"""Tag sets: parse, fill in from the seed, and make them consistent with the game's rules.

A tag set is a plain dict. Anything you don't give is picked from the seed (same seed -> same tags).
"""
from __future__ import annotations

import random

from . import world

TIME_BANDS = {  # minutes after midnight (inclusive start, inclusive end)
    "small_hours": (0, 330), "morning": (360, 719), "afternoon": (720, 1019),
    "evening": (1020, 1259), "night": (1260, 1380),
}
LEVELS = {"low": 25, "mid": 50, "high": 80}
HABITS = ["athletic", "studious", "prankster"]
BOOL_TAGS = ["lab_passed", "clue_found", "registrar_pings", "day1", "rushes_tool"]
ALL_TAGS = ["time_of_day", "location", "npcs_present", "athletic", "studious", "prankster",
            "reputation", "lab_passed", "clue_found", "registrar_pings", "day1", "rushes_tool", "log_seed"]
REPUTATION = {"punch_up": 80, "neutral": 50, "troublemaker": 30}  # punch-up standing, 0-100, starts at 50


def rng_for(seed: int, salt: str = "") -> random.Random:
    return random.Random(f"hbt-cs:{seed}:{salt}")  # str seeds are hashed (sha512): stable everywhere


def parse_tags(items) -> dict:
    """['time_of_day=night', 'npcs_present=mara+neighbor', 'habits=athletic+prankster'] -> dict"""
    out: dict = {}
    for it in items or []:
        if "=" not in it:
            raise ValueError(f"tag must look like name=value, got {it!r}")
        k, v = it.split("=", 1)
        k = k.strip()
        v = v.strip()
        if k == "habits":  # shortcut: habits=athletic+prankster -> those are high, the rest low
            hs = {h for h in v.split("+") if h}
            for h in hs:
                if h not in HABITS:
                    raise ValueError(f"unknown habit {h!r}")
            for h in HABITS:
                out[h] = "high" if h in hs else "low"
        elif k == "npcs_present":
            out[k] = sorted({x for x in v.split("+") if x})
        elif k in BOOL_TAGS:
            if v.lower() not in ("true", "false", "yes", "no", "1", "0"):
                raise ValueError(f"{k} must be true/false")
            out[k] = v.lower() in ("true", "yes", "1")
        elif k == "log_seed":
            out[k] = int(v)
        elif k in ALL_TAGS:
            out[k] = v
        else:
            raise ValueError(f"unknown tag {k!r}; known: {', '.join(ALL_TAGS)}")
    return out


def _level_value(v) -> int:
    if isinstance(v, int):
        return max(0, min(100, v))
    if v in LEVELS:
        return LEVELS[v]
    return max(0, min(100, int(v)))


def fill_tags(seed: int, given: dict | None = None) -> tuple[dict, list]:
    """Return (final tags, notes). Notes list anything we had to adjust to keep the tags legal."""
    g = dict(given or {})
    r = rng_for(seed, "tags")
    notes: list = []
    t: dict = {}
    t["time_of_day"] = g.get("time_of_day") or r.choice(sorted(TIME_BANDS))
    if t["time_of_day"] not in TIME_BANDS:
        raise ValueError(f"time_of_day must be one of {sorted(TIME_BANDS)}")
    for h in HABITS:
        t[h] = _level_value(g[h]) if h in g else r.choice([15, 30, 45, 55, 65, 80, 90])
    t["reputation"] = g.get("reputation") or r.choice(sorted(REPUTATION))
    if t["reputation"] not in REPUTATION:
        raise ValueError(f"reputation must be one of {sorted(REPUTATION)}")
    t["lab_passed"] = g["lab_passed"] if "lab_passed" in g else r.random() < 0.3
    t["clue_found"] = g["clue_found"] if "clue_found" in g else (t["lab_passed"] and r.random() < 0.3)
    t["registrar_pings"] = g["registrar_pings"] if "registrar_pings" in g else r.random() < 0.8
    t["day1"] = g["day1"] if "day1" in g else r.random() < 0.4
    t["rushes_tool"] = g["rushes_tool"] if "rushes_tool" in g else r.random() < 0.3
    t["log_seed"] = g.get("log_seed", 2000 + seed)
    # --- keep the combination legal (the tool and the clue only exist after the lab) ---
    if t["clue_found"] and not t["lab_passed"]:
        t["lab_passed"] = True
        notes.append("clue_found needs the tool, and the tool needs the lab: set lab_passed=true")
    if t["clue_found"] and not t["registrar_pings"]:
        t["registrar_pings"] = True
        notes.append("clue_found needs registrar pings in the logs: set registrar_pings=true")
    if t["day1"] and t["lab_passed"]:
        t["day1"] = False
        notes.append("moving day is day 1, before any lab: set day1=false because lab_passed=true")
    if t["day1"] and t["time_of_day"] in ("night", "small_hours"):
        t["time_of_day"] = "afternoon"
        notes.append("moving day happens in the afternoon: set time_of_day=afternoon")
    # --- who is around at the start: pick a real (clock, place) where the schedule agrees ---
    lo, hi = TIME_BANDS[t["time_of_day"]]
    want = sorted(set(g.get("npcs_present") or []))
    for k in want:
        if k not in {n.key for n in world.roster()}:
            raise ValueError(f"unknown npc {k!r}")
    loc_pref = g.get("location")
    if loc_pref and loc_pref not in world.AREAS:
        raise ValueError(f"location must be one of {world.AREAS}")
    minutes = list(range(lo, hi + 1))
    r.shuffle(minutes)
    places = [loc_pref] if loc_pref else []
    places += [a for a in world.AREAS if a != loc_pref and a != "apartment"]

    def fits(m, loc, ks):
        return all(world.npc(k).area_at(m) == loc for k in ks)

    chosen = None
    for ks in ([want] if want else [[]]) + [[k] for k in want] + ([[]] if want else []):
        for loc in places or world.AREAS:
            hit = next((m for m in minutes if fits(m, loc, ks)), None)
            if hit is not None:
                chosen = (hit, loc, ks)
                break
        if chosen:
            break
    if chosen is None:  # nobody wanted and nothing fits is impossible; keep a safe default
        chosen = (minutes[0], loc_pref or "apartment", [])
    m, loc, ks = chosen
    if want and sorted(ks) != want:
        notes.append(f"nobody's schedule puts {want} together in the {t['time_of_day']}"
                     f"{' at ' + loc_pref if loc_pref else ''}; kept {ks or 'nobody'}")
    if loc_pref and loc != loc_pref:
        notes.append(f"schedule can't put the wanted people at {loc_pref} in the {t['time_of_day']}; used {loc}")
    if not want and not loc_pref:  # free choice: anywhere is fine, apartment too
        loc = r.choice(world.AREAS)
        ks = [n.key for n in world.roster() if n.area_at(m) == loc]
    t["start_clock"] = m
    t["location"] = loc
    t["npcs_present"] = sorted(n.key for n in world.roster() if n.area_at(m) == loc)  # who the schedule really puts there
    if want:
        missing = [k for k in want if k not in t["npcs_present"]]
        if missing:
            notes.append(f"could not seat {missing} at the start")
    return t, notes
