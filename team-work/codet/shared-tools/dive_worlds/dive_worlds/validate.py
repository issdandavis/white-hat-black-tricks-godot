"""Structural checks for a generated (or hand-edited) Dive world. validate(world) -> list of issues.

An issue is {"level": "error"|"warning", "code": str, "message": str, "where": str}. Errors make the CLI exit 1.
The solver walks the floor the way a player would: open paths, solve code locks once reached, collect sigils,
open the boss gate only with every sigil, so a world that can't be finished is an error.
"""
import re

from . import data as D
from .generator import SCHEMA, check_code_puzzle
from .originality import scan

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _issue(out, level, code, message, where=""):
    out.append({"level": level, "code": code, "message": message, "where": where})


def solve_floor(floor):
    """Return (reachable room ids, boss_cleared bool, steps) following the progression rules."""
    rooms = {r["id"]: r for r in floor["rooms"]}
    adj = {rid: [] for rid in rooms}
    for e in floor["edges"]:
        if e["a"] in adj and e["b"] in adj:
            adj[e["a"]].append((e["b"], e))
            adj[e["b"]].append((e["a"], e))
    start = floor["safe_town"]
    have, reached, opened_doors, steps = set(), {start}, set(), 0
    changed = True
    while changed and steps < 10000:
        changed = False
        steps += 1
        for rid in sorted(reached):
            r = rooms[rid]
            for s in r.get("grants", []):
                if s not in have and r["archetype"] != "code_lock":
                    have.add(s)
                    changed = True
            if r["archetype"] == "code_lock":
                op = r.get("lock", {}).get("opens", "")
                if op.startswith("door:") and op[5:] not in opened_doors:
                    opened_doors.add(op[5:])
                    changed = True
                for s in r.get("grants", []):
                    if s not in have:
                        have.add(s)
                        changed = True
        for rid in sorted(reached):
            for nb, e in adj[rid]:
                if nb in reached:
                    continue
                k = e["kind"]
                ok = True
                if k == "dive_locked":
                    ok = nb in opened_doors or rid in opened_doors
                elif k == "dive_gate":
                    tgt = rooms[nb] if rooms[nb]["archetype"] == "boss_gate" else rooms[rid]
                    ok = set(tgt.get("requires", [])) <= have
                if ok:
                    reached.add(nb)
                    changed = True
    return reached, floor["boss_room"] in reached, have


def validate(world):
    out = []
    if not isinstance(world, dict):
        _issue(out, "error", "type", "world must be a JSON object")
        return out
    if world.get("schema") != SCHEMA:
        _issue(out, "error", "schema", f"schema must be {SCHEMA!r}, got {world.get('schema')!r}")
    if world.get("rank") not in D.RANKS:
        _issue(out, "error", "rank", f"rank {world.get('rank')!r} is not one of {D.RANKS}")
    if world.get("theme") not in D.THEMES:
        _issue(out, "error", "theme", f"unknown theme {world.get('theme')!r}")
    for k, v in (world.get("palette") or {}).items():
        if not HEX.match(str(v)):
            _issue(out, "error", "palette", f"palette {k} is not #rrggbb: {v!r}")
    floors = world.get("floors") or []
    if not floors:
        _issue(out, "error", "floors", "world has no floors")
    if world.get("floors_count") not in (None, len(floors)):
        _issue(out, "error", "floors", f"floors_count {world.get('floors_count')} != {len(floors)} floors")
    rg = world.get("red_gate")
    if rg:
        if world.get("rank") in ("E", "D", "C"):
            _issue(out, "error", "red_gate", "red gates only appear at rank B or higher")
        if not rg.get("log_out_available", False):
            _issue(out, "error", "canon", "a red gate must keep log-out available (design-doc canon)")
    if not (world.get("rules") or {}).get("log_out_always", False):
        _issue(out, "error", "canon", "rules.log_out_always must be true (a Dive always has a log-out button)")
    all_ids = set()
    for fl in floors:
        fi = fl.get("index")
        cols, rows = fl.get("grid", [0, 0])
        rooms = fl.get("rooms", [])
        ids = [r["id"] for r in rooms]
        if len(ids) != len(set(ids)):
            _issue(out, "error", "dup_id", "duplicate room id on floor", f"floor {fi}")
        for i in ids:
            if i in all_ids:
                _issue(out, "error", "dup_id", f"room id {i} used on two floors")
            all_ids.add(i)
        cells = [tuple(r["cell"]) for r in rooms]
        if len(cells) != len(set(cells)):
            _issue(out, "error", "dup_cell", "two rooms share a grid cell", f"floor {fi}")
        for r in rooms:
            c, rr = r["cell"]
            if not (0 <= c < cols and 0 <= rr < rows):
                _issue(out, "error", "cell_bounds", f"room {r['id']} cell {r['cell']} outside grid {cols}x{rows}")
            if r["archetype"] not in D.ARCHETYPES:
                _issue(out, "error", "archetype", f"room {r['id']} has unknown archetype {r['archetype']!r}")
            if r["archetype"] == "code_lock":
                p = (r.get("lock") or {}).get("puzzle")
                if not p or not check_code_puzzle(p):
                    _issue(out, "error", "code_puzzle", f"code lock {r['id']} examples don't match the reference solution")
            if r["archetype"] == "safe_town" and r.get("enemies"):
                _issue(out, "error", "safe_combat", f"safe town {r['id']} has enemies")
        counts = {a: sum(1 for r in rooms if r["archetype"] == a) for a in D.ARCHETYPES}
        if counts["safe_town"] != 1:
            _issue(out, "error", "safe_town", f"floor {fi} needs exactly one safe town (has {counts['safe_town']})")
        if counts["boss_gate"] != 1:
            _issue(out, "error", "boss_gate", f"floor {fi} needs exactly one boss gate (has {counts['boss_gate']})")
        if counts["code_lock"] < 1:
            _issue(out, "warning", "code_lock", f"floor {fi} has no code lock (the CampusOS hook)")
        pos = {r["id"]: tuple(r["cell"]) for r in rooms}
        for e in fl.get("edges", []):
            if e["a"] not in pos or e["b"] not in pos:
                _issue(out, "error", "edge_ref", f"edge {e['a']}-{e['b']} references a missing room", f"floor {fi}")
                continue
            (x1, y1), (x2, y2) = pos[e["a"]], pos[e["b"]]
            if abs(x1 - x2) + abs(y1 - y2) != 1:
                _issue(out, "error", "edge_adjacent", f"edge {e['a']}-{e['b']} joins cells that are not grid neighbours")
            if e["kind"] not in D.PATH_KINDS:
                _issue(out, "error", "edge_kind", f"edge kind {e['kind']!r} unknown")
        boss = next((r for r in rooms if r["archetype"] == "boss_gate"), None)
        if boss is not None:
            sig = {s for r in rooms for s in r.get("grants", [])}
            if set(boss.get("requires", [])) != sig:
                _issue(out, "error", "boss_rule", f"boss gate {boss['id']} must require exactly the floor's sigils")
            if not sig:
                _issue(out, "warning", "boss_rule", f"floor {fi} has no sigils; the gate opens immediately")
        if fl.get("safe_town") in pos and fl.get("boss_room") in pos:
            reached, ok, _ = solve_floor(fl)
            if not ok:
                _issue(out, "error", "unsolvable", f"floor {fi}: the boss room can't be reached by the progression rules")
            unreached = sorted(set(pos) - reached)
            if unreached:
                _issue(out, "error", "unreachable", f"floor {fi}: rooms never reachable: {', '.join(unreached)}")
    trig_ok = re.compile(r"^(on_enter_world|on_world_clear|on_logout|on_enter_floor:\d+|on_clear_any_trial:\d+|"
                         r"(on_enter_room|on_clear|on_discover|on_gate_locked):[a-z0-9.]+|on_boss_phase:[a-z0-9.]+:\d+)$")
    for m in world.get("messages", []):
        t = m.get("trigger", "")
        if not trig_ok.match(t):
            _issue(out, "error", "message_trigger", f"message {m.get('id')} has a bad trigger {t!r}")
        else:
            parts = t.split(":")
            if len(parts) >= 2 and "." in parts[1] and parts[1] not in all_ids:
                _issue(out, "error", "message_trigger", f"message {m.get('id')} points at unknown room {parts[1]}")
        if m.get("style") not in D.MESSAGE_STYLES:
            _issue(out, "error", "message_style", f"message {m.get('id')} has unknown style {m.get('style')!r}")
    for p, term in scan(world):
        _issue(out, "error", "originality", f"banned name {term!r} found", p)
    return out


def errors(issues):
    return [i for i in issues if i["level"] == "error"]
