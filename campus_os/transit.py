"""HarborNet Transit Log Parser: the tool Jules unlocks by passing the last-bus lab.

Fictional logs only. Reads from the in-memory VFS using a read-only consent token,
and returns a short readable summary plus a receipt of what it touched.
Line formats (fictional):
  2026-09-01T23:44 BUS=LAST STOP=Cafe_Row SENSOR=OK COUNT=4
  2026-09-01T23:44 BUS=LAST STOP=Cafe_Row SENSOR=DROP COUNT=0
  2026-09-01T23:44 CLIPBOARD STOP=Cafe_Row COUNT=6
  2026-09-01T23:41 EVT HOST=registrar.harbor.campus KIND=sync-ping SSID=...
Timing matches the Godot slice: the last bus sits at the Cafe Row stop 23:42-23:45 and is
gone at 23:45, so boarding counts and the driver's clipboard are stamped 23:44 (while it is
there), and the registrar sync-ping at 23:41 lands just before it loads.
"""
from __future__ import annotations

import datetime
import json
import random
import re
from pathlib import Path

from .vfs import FakeFS, ConsentError

LOG_DIR = "/campus/harbornet/transit"
STOPS = ["Library Loop", "Union Steps", "Cafe Row", "Laundry Corner", "Dorm Gate", "Harbor End"]
ODD_SSID = "FreeCafeWifi_TotallyLegit"
TOOL = "harbornet_transit_log_parser"
BOARD_TIME = "23:44"      # last bus at the stop 23:42-23:45 (departs 23:45)
CLIPBOARD_TIME = "23:44"  # the driver tallies before pulling out
DEFAULT_PROFILE = Path(__file__).resolve().parent.parent / ".harbor_state" / "profile.json"


def generate_logs(seed: int = 2026, nights: int = 28) -> dict[str, str]:
    """Seeded fictional log files, one per night. Returns {path: text}."""
    rng = random.Random(seed)
    start = datetime.date(2026, 9, 1)
    files = {}
    gap_night = rng.randrange(5, nights - 3)
    junk_night = rng.randrange(1, nights - 1)
    for n in range(nights):
        day = start + datetime.timedelta(days=n)
        ds, wd = day.isoformat(), day.strftime("%a")
        cafe_open = wd in ("Tue", "Wed", "Thu", "Fri", "Sat")
        sync = rng.random() < 0.7  # the mystery: a registrar-side ping at 23:41
        lines = []
        if sync:
            lines.append(f"{ds}T23:41 EVT HOST=registrar.harbor.campus KIND=sync-ping SSID={ODD_SSID}")
        for stop in STOPS:
            if stop == "Cafe Row":
                true = rng.randint(4, 7) if cafe_open else rng.randint(0, 1)
            elif stop == "Laundry Corner":
                true = rng.randint(1, 2)
            elif stop == "Harbor End":
                true = 0
            else:
                true = rng.randint(0, 1)
            if n == gap_night and stop == "Dorm Gate":
                continue  # silent gap: the stop never reported
            key = stop.replace(" ", "_")
            if stop == "Cafe Row" and sync:
                lines.append(f"{ds}T{BOARD_TIME} BUS=LAST STOP={key} SENSOR=DROP COUNT=0")
                lines.append(f"{ds}T{CLIPBOARD_TIME} CLIPBOARD STOP={key} COUNT={true}")
            else:
                lines.append(f"{ds}T{BOARD_TIME} BUS=LAST STOP={key} SENSOR=OK COUNT={true}")
        if n == junk_night:
            lines.insert(2, "##\x07 garbled frame ##")
        files[f"{LOG_DIR}/{ds}.log"] = "\n".join(lines) + "\n"
    return files


def make_vfs(seed: int = 2026) -> FakeFS:
    return FakeFS(generate_logs(seed))


_ROW = re.compile(r"^(\d{4}-\d{2}-\d{2})T\d\d:\d\d BUS=LAST STOP=(\w+) SENSOR=(OK|DROP) COUNT=(\d+)$")
_CLIP = re.compile(r"^(\d{4}-\d{2}-\d{2})T\d\d:\d\d CLIPBOARD STOP=(\w+) COUNT=(\d+)$")
_EVT = re.compile(r"^(\d{4}-\d{2}-\d{2})T(\d\d:\d\d) EVT HOST=([\w.]+) KIND=([\w-]+) SSID=(\S+)$")


def parse(texts: dict[str, str]) -> dict:
    rows, clip, evts, bad = {}, {}, {}, 0
    for _path, text in sorted(texts.items()):
        for line in text.splitlines():
            if not line.strip():
                continue
            if (m := _ROW.match(line)):
                rows[(m[1], m[2].replace("_", " "))] = (m[3], int(m[4]))
            elif (m := _CLIP.match(line)):
                clip[(m[1], m[2].replace("_", " "))] = int(m[3])
            elif (m := _EVT.match(line)):
                evts[m[1]] = {"time": m[2], "host": m[3], "kind": m[4], "ssid": m[5]}
            else:
                bad += 1
    nights = sorted({d for d, _ in rows} | set(evts))
    per_stop: dict[str, dict] = {s: {"nights": {}, "dropouts": 0} for s in STOPS}
    dropouts, gaps = [], []
    for d in nights:
        for s in STOPS:
            if (d, s) not in rows:
                gaps.append({"night": d, "stop": s})
                continue
            status, n = rows[(d, s)]
            if status == "DROP":
                dropouts.append({"night": d, "stop": s})
                per_stop[s]["dropouts"] += 1
                n = clip.get((d, s), n)  # driver's clipboard fills the hole
            per_stop[s]["nights"][d] = n
    avg = {s: round(sum(v["nights"].values()) / len(v["nights"]), 2) if v["nights"] else 0.0
           for s, v in per_stop.items()}
    return {"nights": nights, "per_stop": per_stop, "avg_by_stop": avg, "dropouts": dropouts,
            "gaps": gaps, "unreadable_lines": bad, "events": evts}


def find_clue(p: dict) -> dict | None:
    """The in-world mystery: do sensor dropouts line up with registrar sync pings?"""
    drop_nights = {d["night"] for d in p["dropouts"]}
    sync = {d for d, e in p["events"].items() if e["host"] == "registrar.harbor.campus"}
    if len(drop_nights) < 3 or not drop_nights <= sync:
        return None
    ssids = sorted({p["events"][d]["ssid"] for d in drop_nights})
    return {"nights": len(drop_nights), "host": "registrar.harbor.campus", "time": "23:41",
            "ssids": ssids, "sync_nights_without_dropout": len(sync - drop_nights)}


def summarize(p: dict, clue: dict | None) -> str:
    best = max(p["avg_by_stop"], key=p["avg_by_stop"].get)
    out = [f"TRANSIT LOG PARSER  ({len(p['nights'])} nights of last-bus logs)",
           f"Busiest stop: {best} at {p['avg_by_stop'][best]} riders a night (clipboard counts used where the sensor died)."]
    out += [f"  {s:<15} {p['avg_by_stop'][s]:>5}  dropouts: {p['per_stop'][s]['dropouts']}" for s in STOPS]
    nd = len(p["dropouts"])
    out.append(f"Sensor dropouts: {nd}" + (f" (all at {p['dropouts'][0]['stop']})" if nd and len({d['stop'] for d in p['dropouts']}) == 1 else ""))
    if p["gaps"]:
        g = p["gaps"][0]
        out.append(f"Silent gaps: {len(p['gaps'])} (e.g. {g['stop']} never reported on {g['night']})")
    if p["unreadable_lines"]:
        out.append(f"Unreadable lines skipped: {p['unreadable_lines']}")
    if clue:
        out.append(f"!! ODD PATTERN: on all {clue['nights']} dropout nights, {clue['host']} sent a 'sync-ping' at "
                   f"{clue['time']}, right before the bus loaded, and a Wi-Fi name '{clue['ssids'][0]}' showed up with it.")
        out.append("   Someone's job at the registrar runs while Mara's bus fills. Coincidence? Worth a closer look "
                   "(and a careful word with someone who can actually fix it).")
    else:
        out.append("No odd pattern found in these logs.")
    return "\n".join(out)


def gate_check(profile_path=None) -> tuple[bool, str]:
    from labs import last_bus_lab as L
    path = profile_path or DEFAULT_PROFILE
    prof = L.load_profile(path)
    if TOOL in prof["unlocked_tools"] and any(r.get("passed") for r in prof["receipts"]):
        return True, "ok"
    return False, ("This tool is still locked. Finish the last-bus lab on your PC first "
                   "(python3 -m labs.last_bus_lab --starter), prove the bus isn't empty, and it unlocks.")


def run_tool(profile_path=None, seed: int = 2026, night: str | None = None, fs: FakeFS | None = None) -> dict:
    ok, msg = gate_check(profile_path)
    if not ok:
        return {"ok": False, "locked": True, "message": msg}
    fs = fs or make_vfs(seed)
    token = fs.grant(LOG_DIR, "r")  # consent: read-only, this folder only
    try:
        names = fs.listdir(LOG_DIR, token)
        texts = {f"{LOG_DIR}/{n}": fs.read(f"{LOG_DIR}/{n}", token) for n in names
                 if not night or n == f"{night}.log"}
    except ConsentError as e:  # pragma: no cover - defensive
        return {"ok": False, "message": str(e)}
    finally:
        fs.revoke(token)
    if not texts:
        return {"ok": False, "message": f"No log found for {night}."}
    p = parse(texts)
    clue = find_clue(p)
    return {"ok": True, "summary": summarize(p, clue), "clue": clue, "avg_by_stop": p["avg_by_stop"],
            "dropouts": p["dropouts"], "gaps": p["gaps"], "unreadable_lines": p["unreadable_lines"],
            "nights": len(p["nights"]), "receipt": fs.receipt()}
