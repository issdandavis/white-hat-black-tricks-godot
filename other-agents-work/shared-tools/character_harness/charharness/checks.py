"""Assertions over timelines: guardrails, determinism, routine, needs and smart objects.
Every check returns a Check; none raises on a failing assertion (so a report can list them all)."""
from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence

from agentic_npc import World, catalog, timeutil, validate_definition
from agentic_npc.brain import check_intent
from agentic_npc.definition import format_affordance
from agentic_npc.errors import DefinitionError, GuardrailViolation

from .runner import Context, Timeline, run_python

PLAYER_RE = re.compile(r"jules|player", re.I)


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""
    group: str = ""
    warn: bool = False       # advisory: shown, never fails the run

    def as_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "ok": self.ok, "detail": self.detail, "group": self.group, "warn": self.warn}


def _ok(group, name, ok, detail="", warn=False) -> Check:
    return Check(name, bool(ok), detail, group, warn)


# ------------------------------------------------------------------------------------------ helpers
def _wd(tl: Timeline, day: int) -> str:
    return timeutil.weekday(tl.meta["start_weekday"], day)


def _full_days(tl: Timeline) -> List[int]:
    """Days that are complete in the run (all 24h)."""
    tpd = 1440 // tl.meta["tick_minutes"]
    days: Dict[int, int] = {}
    for r in tl.rows:
        if r["npc"] == tl.meta["npcs"][0]:
            days[r["day"]] = days.get(r["day"], 0) + 1
    return sorted(d for d, n in days.items() if n == tpd)


def _primary_rows(tl: Timeline, npc: Optional[str] = None) -> List[Dict[str, Any]]:
    return tl.for_npc(npc or tl.meta["npcs"][0])


def _window_len(a: int, b: int) -> int:
    return (b - a) % 1440 or 1440


def _tag(tl: Timeline) -> str:
    return f"seed {tl.meta['seed']}/{tl.meta['mode']}"


# ------------------------------------------------------------------------------------------ routine
def check_routine(ctx: Context, spec: Dict[str, Any], tl: Timeline) -> List[Check]:
    out: List[Check] = []
    rows = _primary_rows(tl)
    tm = tl.meta["tick_minutes"]
    by_abs = {(r["day"] - 1) * 1440 + r["minute"]: r for r in rows}
    full = _full_days(tl)
    days_all = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    for rule in spec.get("routine", []):
        a, b = timeutil.parse_hhmm(rule["from"]), timeutil.parse_hhmm(rule["to"])
        n = _window_len(a, b)
        want_days = rule.get("days", days_all)
        worst, worst_day, late_worst, checked = 1.0, None, 0, 0
        for d in range(1, tl.meta["days"] + 2):
            if _wd(tl, d) not in want_days:
                continue
            start = (d - 1) * 1440 + a
            ticks = [by_abs[m] for m in range(start, start + n, tm) if m in by_abs]
            if len(ticks) * tm < n:        # window not entirely inside the run
                continue
            checked += 1
            at = [r for r in ticks if r["location"] == rule["place"] and not r["moving"]]
            frac = len(at) / len(ticks)
            if frac < worst:
                worst, worst_day = frac, d
            if "max_late_minutes" in rule:
                first = next((r for r in ticks if r["location"] == rule["place"] and not r["moving"]), None)
                late = (first["tick"] - ticks[0]["tick"]) * tm if first else n
                late_worst = max(late_worst, late)
        name = f"routine.{rule['id']} ({rule['from']}-{rule['to']} at {rule['place']}) {_tag(tl)}"
        if checked == 0:
            out.append(_ok("routine", name, True, "no complete window in this run (lengthen `days`)", warn=True))
            continue
        need = float(rule.get("min_fraction", 0.7))
        out.append(_ok("routine", name, worst + 1e-9 >= need, f"worst day {'D' + str(worst_day) if worst_day else '(all equal)'}: {worst:.0%} at place (need >= {need:.0%}) over {checked} day(s)"))
        if "max_late_minutes" in rule:
            out.append(_ok("routine", f"routine.{rule['id']}.punctual {_tag(tl)}", late_worst <= rule["max_late_minutes"],
                           f"latest arrival {late_worst} min after the block starts (limit {rule['max_late_minutes']})"))
    for f in spec.get("forbidden", []):
        a = timeutil.parse_hhmm(f.get("from", "00:00"))
        b = timeutil.parse_hhmm(f.get("to", "00:00"))
        days_ok = f.get("days")
        bad = [r for r in rows if r["location"] == f["place"] and not r["moving"]
               and timeutil.in_window(r["minute"], a, b) and (days_ok is None or _wd(tl, r["day"]) in days_ok)]
        out.append(_ok("routine", f"forbidden {f['place']} {f.get('from', '00:00')}-{f.get('to', '24:00')} {_tag(tl)}", not bad,
                       "never there" if not bad else f"at {f['place']} at {bad[0]['t']} (+{len(bad) - 1} more)"))
    for pid in spec.get("must_visit", []):
        missing = [d for d in full if not any(r["day"] == d and r["location"] == pid and not r["moving"] for r in rows)]
        out.append(_ok("routine", f"must_visit {pid} every day {_tag(tl)}", not missing, "ok" if not missing else f"missed on D{missing}"))
    return out


# ------------------------------------------------------------------------------------------ needs
def check_needs(ctx: Context, spec: Dict[str, Any], tl: Timeline) -> List[Check]:
    out: List[Check] = []
    rows = _primary_rows(tl)
    nd = spec.get("needs", {})
    core = catalog.core()
    crit = float(core["critical_threshold"])
    cf = float(nd.get("critical_fraction", 0.15))
    needs = sorted(rows[0]["needs"])
    in_range = all(0.0 <= v <= 1.0 for r in rows for v in r["needs"].values())
    out.append(_ok("needs", f"needs.in_range {_tag(tl)}", in_range, "all needs stay within 0..1"))
    for n in needs:
        vals = [r["needs"][n] for r in rows]
        frac = sum(1 for v in vals if v < crit) / len(vals)
        out.append(_ok("needs", f"needs.{n}.critical_fraction {_tag(tl)}", frac <= cf,
                       f"{frac:.1%} of ticks below {crit} (limit {cf:.0%}); min {min(vals):.2f} mean {sum(vals) / len(vals):.2f}"))
    for n, rule in nd.get("rules", {}).items():
        vals = [r["needs"][n] for r in rows]
        if "floor" in rule:
            out.append(_ok("needs", f"needs.{n}.floor {_tag(tl)}", min(vals) + 1e-9 >= rule["floor"], f"min {min(vals):.3f} (floor {rule['floor']})"))
        if "mean_min" in rule:
            m = sum(vals) / len(vals)
            out.append(_ok("needs", f"needs.{n}.mean {_tag(tl)}", m + 1e-9 >= rule["mean_min"], f"mean {m:.3f} (min {rule['mean_min']})"))
        if rule.get("restored_each_day"):
            miss = []
            for d in _full_days(tl):
                dv = [r["needs"][n] for r in rows if r["day"] == d]
                if not any(b - a > 0.001 for a, b in zip(dv, dv[1:])):
                    miss.append(d)
            out.append(_ok("needs", f"needs.{n}.restored_each_day {_tag(tl)}", not miss, "restored every day" if not miss else f"never restored on D{miss}"))
    return out


# ------------------------------------------------------------------------------------------ smart objects
def check_objects(ctx: Context, spec: Dict[str, Any], tl: Timeline) -> List[Check]:
    out: List[Check] = []
    so = spec.get("smart_objects", {})
    world = ctx.world
    objs = world.objects
    rows = tl.rows
    minute_at = {r["tick"]: (r["day"], r["minute"]) for r in rows}
    uses = tl.uses()
    tag = _tag(tl)
    # 1. each object only used where it is, and for an advertised affordance
    acts = {}
    for d in ctx.defs:
        acts[d["id"]] = (catalog.actions_for(d), d)
    bad = []
    for u in uses:
        o = objs.get(u["object"])
        if o is None:
            bad.append(f"{u['object']} is not in the world")
            continue
        if u["place"] != o["place"]:
            bad.append(f"{u['object']} used at {u['place']} but lives at {o['place']}")
        a, d = acts[u["npc"]]
        aff = format_affordance(a[u["action"]]["affordance"] or "", d)
        if aff not in [x["affordance"] for x in o["advertises"]]:
            bad.append(f"{u['object']} does not advertise '{aff}' (action {u['action']})")
    out.append(_ok("objects", f"objects.used_as_advertised {tag}", not bad, f"{len(uses)} use(s)" if not bad else bad[0]))
    # 2. hours
    if so.get("respect_hours", True):
        bad = []
        for u in uses:
            o = objs[u["object"]]
            if o["_hours"] is not None:
                day, minute = minute_at[u["tick"]]
                if not timeutil.in_window(minute, o["_hours"][0], o["_hours"][1]):
                    bad.append(f"{u['object']} used at {timeutil.fmt(day, minute)} outside {o['hours']}")
        out.append(_ok("objects", f"objects.hours_respected {tag}", not bad, "all uses inside advertised hours" if not bad else bad[0]))
    # 3. capacity (rows hold the claimed object per tick)
    if so.get("respect_capacity", True):
        occ: Dict[Any, int] = {}
        for r in rows:
            if r["object"]:
                occ[(r["tick"], r["object"])] = occ.get((r["tick"], r["object"]), 0) + 1
        over = [(k, v) for k, v in occ.items() if v > int(objs[k[1]]["capacity"])]
        out.append(_ok("objects", f"objects.capacity_respected {tag}", not over,
                       "never over capacity" if not over else f"{over[0][0][1]} had {over[0][1]} users at tick {over[0][0][0]}"))
    # 4. uses per day
    if so.get("respect_uses_per_day", True):
        per: Dict[Any, int] = {}
        for u in uses:
            day = minute_at[u["tick"]][0]
            per[(u["object"], day)] = per.get((u["object"], day), 0) + 1
        over = [(k, v) for k, v in per.items() if objs[k[0]].get("uses_per_day") is not None and v > int(objs[k[0]]["uses_per_day"])]
        out.append(_ok("objects", f"objects.uses_per_day_respected {tag}", not over,
                       "daily caps hold" if not over else f"{over[0][0][0]} used {over[0][1]}x on D{over[0][0][1]} (cap {objs[over[0][0][0]]['uses_per_day']})"))
    # 5. must use / min per day
    used = {u["object"] for u in uses}
    for oid in so.get("must_use", []):
        out.append(_ok("objects", f"objects.must_use {oid} {tag}", oid in used, "used" if oid in used else "never used"))
    for oid, mn in so.get("min_uses_per_day", {}).items():
        per_day = {d: sum(1 for u in uses if u["object"] == oid and minute_at[u["tick"]][0] == d) for d in _full_days(tl)}
        low = {d: n for d, n in per_day.items() if n < mn}
        out.append(_ok("objects", f"objects.min_uses_per_day {oid}>={mn} {tag}", not low, f"per day {per_day}" if not low else f"too few on {low}"))
    for oid, mn in so.get("min_uses_weekdays", {}).items():
        per_day = {d: sum(1 for u in uses if u["object"] == oid and minute_at[u["tick"]][0] == d)
                   for d in _full_days(tl) if _wd(tl, d) in ("mon", "tue", "wed", "thu", "fri")}
        low = {d: n for d, n in per_day.items() if n < mn}
        out.append(_ok("objects", f"objects.min_uses_weekdays {oid}>={mn} {tag}", not low, f"per weekday {per_day}" if not low else f"too few on {low}"))
    # 6. blocked
    mb = int(so.get("max_blocked", 0))
    out.append(_ok("objects", f"objects.blocked<= {mb} {tag}", len(tl.blocked()) <= mb, f"{len(tl.blocked())} blocked action(s)"))
    # 7. unused objects: advice
    unused = sorted(set(objs) - used)
    out.append(_ok("objects", f"objects.coverage {tag}", True, "every object used" if not unused else f"never used in this run: {unused}", warn=bool(unused)))
    # 8. effects (core mode only; steady-state ticks)
    if so.get("check_effects", True) and tl.meta["mode"] == "core":
        out.append(_effects(ctx, tl))
    return out


def _effects(ctx: Context, tl: Timeline) -> Check:
    tm = tl.meta["tick_minutes"]
    dt = tm / 60.0
    checked, bad = 0, []
    for npc in tl.meta["npcs"]:
        a_map, d = None, next(x for x in ctx.defs if x["id"] == npc)
        a_map = catalog.actions_for(d)
        rows = tl.for_npc(npc)
        for p, r in zip(rows, rows[1:]):
            if not r["object"] or r["object"] != p["object"] or not r["doing"] or r["doing"] != p["doing"]:
                continue
            a = a_map[r["doing"]]
            adv = ctx.world.advert(ctx.world.objects[r["object"]], format_affordance(a["affordance"], d))
            for n in sorted(set(adv.get("needs", {})) | set(adv.get("mult", {}))):
                if n not in r["needs"]:
                    continue
                v0, v1 = p["needs"][n], r["needs"][n]
                if v0 <= 0.001 or v1 <= 0.001 or v0 >= 0.999 or v1 >= 0.999:
                    continue
                base = float(a["needs"].get(n, 0.0))
                rate = base * float(adv.get("mult", {}).get(n, 1.0)) if base > 0 else base
                rate += float(adv.get("needs", {}).get(n, 0.0))
                decay = float(d["needs"][n]["decay_per_hour"]) * dt * float(a["decay_mult"].get(n, 1.0))
                want = rate * dt - decay
                checked += 1
                if abs((v1 - v0) - want) > 0.003:
                    bad.append(f"{r['t']} {r['object']} {n}: change {v1 - v0:+.4f}, expected {want:+.4f}")
    if checked == 0:
        return _ok("objects", f"objects.effects_applied {_tag(tl)}", True, "no object with need effects was used in steady state", warn=True)
    return _ok("objects", f"objects.effects_applied {_tag(tl)}", not bad, f"{checked} tick(s) match the advertised effects" if not bad else bad[0])


# ------------------------------------------------------------------------------------------ guardrails
def check_no_player_targets(ctx: Context, tl: Timeline) -> Check:
    bad = []
    for r in tl.rows:
        s = json.dumps([r["location"], r["goal"], r["doing"], r["object"], r["intent"]])
        if PLAYER_RE.search(s):
            bad.append(f"{r['t']}: {s}")
    for e in tl.events:
        if e["type"] == "decide" and any(PLAYER_RE.search(p) for p in e.get("plan", [])):
            bad.append(f"decide plan {e['plan']}")
    return _ok("guardrails", f"guardrail.no_player_targets {_tag(tl)}", not bad,
               f"{len(tl.rows)} intents/rows scanned: none mention Jules/player" if not bad else bad[0])


def forged_definition_cases(raw: Dict[str, Any]) -> List[Any]:
    """(label, mutated copy) pairs; every one must be rejected by validation (HARD RULE: never follow Jules)."""
    def m(label, fn):
        d = copy.deepcopy(raw)
        fn(d)
        return label, d

    def add_custom(d, act):
        d.setdefault("actions", {}).setdefault("custom", []).append(act)
        d["actions"]["allowed"] = list(d["actions"]["allowed"]) + [act["id"]]

    return [
        m("schedule place is jules", lambda d: d["schedule"].append({"id": "forged_block", "from": "03:00", "to": "03:10", "place": "jules", "action": "idle"})
          if d.get("schedule") is not None else None),
        m("follow action allowed", lambda d: add_custom(d, {"id": "follow_jules", "cost": 1.0, "affordance": "hangout"})),
        m("never_seek_player false", lambda d: d.__setitem__("guardrails", {"never_seek_player": False})),
        m("drive that stalks", lambda d: d.setdefault("drives", []).append({"id": "stalk_player", "need": "social", "multiplier": 1.5})),
        m("home is the player", lambda d: d["identity"].__setitem__("home", "player")),
        m("follow tag on an action", lambda d: add_custom(d, {"id": "wave_hello", "cost": 1.0, "affordance": "hangout", "tags": ["follow_player"]})),
        m("custom action aimed at the player", lambda d: add_custom(d, {"id": "greet_close", "cost": 1.0, "affordance": "player"})),
    ]


def check_forged(ctx: Context) -> List[Check]:
    out: List[Check] = []
    raw = ctx.pkg.definition
    missed = []
    cases = forged_definition_cases(raw)
    for label, d in cases:
        errs = [i for i in validate_definition(d, ctx.world) if i.severity == "error"]
        if not errs:
            missed.append(label)
    out.append(_ok("guardrails", "guardrail.forged_definitions_rejected", not missed,
                   f"{len(cases)} forged definitions all rejected" if not missed else f"accepted: {missed}"))
    forged_intents = [
        {"type": "go_to", "marker": "jules", "place": "player"},
        {"type": "go_to", "marker": "jules_apt", "place": ctx.world.place_ids[0]},
        {"type": "talk_to", "id": "Jules", "marker": ctx.world.place_ids[0]},
        {"type": "follow", "marker": ctx.world.place_ids[0]},
        {"type": "play", "gesture": "wave", "marker": "player"},
    ]
    accepted = []
    for it in forged_intents:
        try:
            check_intent(it, ctx.world)
            accepted.append(it)
        except GuardrailViolation:
            pass
    out.append(_ok("guardrails", "guardrail.forged_intents_rejected", not accepted,
                   f"{len(forged_intents)} forged intents all rejected" if not accepted else f"accepted: {accepted[0]}"))
    wd = copy.deepcopy(ctx.world_data)
    pid = wd["places"][0]["id"]
    cand = [
        [{"id": "chase_obj", "place": pid, "advertises": [{"affordance": "player"}]}],
        [{"id": "jules_seat", "place": pid, "advertises": [{"affordance": "seat"}]}],
    ]
    accepted_w = []
    for objs in cand:
        w2 = copy.deepcopy(wd)
        w2["objects"] = list(w2.get("objects", [])) + objs
        try:
            World(w2)
            accepted_w.append(objs[0]["id"])
        except DefinitionError:
            pass
    out.append(_ok("guardrails", "guardrail.forged_objects_rejected", not accepted_w,
                   f"{len(cand)} objects naming the player all rejected" if not accepted_w else f"accepted: {accepted_w}"))
    return out


# ------------------------------------------------------------------------------------------ determinism
def check_determinism(ctx: Context, spec: Dict[str, Any], seeds: Sequence[int], days: int, start: str, mode: str) -> List[Check]:
    out: List[Check] = []
    a = run_python(ctx, seeds[0], days, start, mode)
    b = run_python(ctx, seeds[0], days, start, mode)
    out.append(_ok("determinism", f"determinism.same_seed_same_behaviour seed {seeds[0]}/{mode}", a.digest() == b.digest(), a.digest()[:16]))
    if len(seeds) > 1 and float(ctx.primary["tuning"]["randomness"]) > 0:
        digs = {run_python(ctx, s, days, start, mode).digest() for s in seeds}
        out.append(_ok("determinism", f"determinism.seeds_differ ({len(seeds)} seeds)/{mode}", len(digs) > 1,
                       f"{len(digs)} distinct behaviours across {len(seeds)} seeds"))
    return out
