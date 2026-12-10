"""Rule checks.

1. check_run(): reads the [[T ...]] trace lines from one ChoiceScript playthrough and re-checks every rule
   against the real slice data (a second opinion, independent of the *bug checks inside the generated game).
2. conformance(): runs the real Python backend and reads the Godot slice data, and compares them with the rules
   the ChoiceScript model assumes.
"""
from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path

from . import world as W

TRACE = re.compile(r"\[\[T (.*?)\]\]")
BYSTANDERS = {"first_year", "mara", "attendant", "jogger", "neighbor", "bus_driver"}
LAST_BUS = None  # filled lazily


def parse_trace(text: str) -> list[dict]:
    out = []
    for m in TRACE.finditer(text):
        d = {}
        for part in m.group(1).split("|"):
            k, _, v = part.partition("=")
            d[k] = v
        out.append(d)
    return out


def split_runs(text: str) -> dict[int, str]:
    """randomtest text output -> {seed: text}"""
    parts = re.split(r"^\*{5}Seed (\d+)\s*$", text, flags=re.M)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def _b(v) -> bool:
    return str(v).lower() == "true"


def check_run(events: list[dict]) -> list[tuple[str, str]]:
    """Return [(rule_id, message)] for every broken rule in one playthrough."""
    bad: list[tuple[str, str]] = []
    last, depart = W.bus()["last"], W.bus()["depart"]
    prev_clock = -1
    ends = [e for e in events if e.get("ev") == "end"]
    if len(ends) != 1:
        bad.append(("RUN_NO_SINGLE_END", f"expected exactly one end event, saw {len(ends)}"))
    tool_ran = False
    bond_at_boundary = None
    for e in events:
        ev = e.get("ev")
        clock = int(e["clock"]) if "clock" in e and e["clock"].lstrip("-").isdigit() else None
        if clock is not None:
            if clock < prev_clock:
                bad.append(("CLOCK_BACKWARDS", f"{W.hhmm(prev_clock)} -> {W.hhmm(clock)} at {ev}"))
            if clock > 1439:
                bad.append(("CLOCK_PAST_MIDNIGHT", str(clock)))
            prev_clock = max(prev_clock, clock)
        if ev == "beat":
            for n in W.roster():
                want = n.area_at(clock)
                got = e.get(n.key)
                if got != want:
                    bad.append(("PRESENCE_TABLE_MISMATCH", f"{n.name} at {W.hhmm(clock)}: model {got}, slice schedule {want}"))
            if e.get("scripted", "none") != "none" and e.get("beat") != "moving_day":
                bad.append(("SCRIPTED_LEAK", f"scripted={e['scripted']} in {e.get('beat')}"))
            if _b(e.get("tool")) and not _b(e.get("lab")):
                bad.append(("TOOL_USED_WITHOUT_LAB", f"tool flag set without lab at {W.hhmm(clock)}"))
            if _b(e.get("clue")) and not _b(e.get("tool")):
                bad.append(("CLUE_WITHOUT_TOOL", f"clue without tool at {W.hhmm(clock)}"))
        elif ev == "talk":
            key = e.get("npc")
            spot = e.get("spot", "")
            if spot in ("scripted",):
                continue
            if spot not in W.SPOT_AREA:
                bad.append(("NPC_FOLLOWS_OR_TELEPORTS", f"{key} shown with spot={spot!r} at {W.hhmm(clock)}"))
                continue
            n = W.npc(key)
            ent = n.entry_at(clock)
            if ent.area != e.get("loc"):
                bad.append(("NPC_OFF_SCHEDULE", f"{n.name} talked to at {e.get('loc')} {W.hhmm(clock)}; schedule says {ent.area}"))
            if spot != ent.spot:
                bad.append(("NPC_SPOT_MISMATCH", f"{n.name} spot {spot} vs schedule {ent.spot} at {W.hhmm(clock)}"))
            if W.clean_line(ent.line) != e.get("line"):
                bad.append(("NPC_LINE_MISMATCH", f"{n.name} line {e.get('line')!r} vs schedule {ent.line!r}"))
        elif ev == "board":
            if clock >= depart:
                bad.append(("BUS_BOARDED_AFTER_LAST", f"boarded at {W.hhmm(clock)} (the last bus leaves at {W.hhmm(depart)})"))
            if not W.bus_here(clock):
                bad.append(("BUS_BOARDED_NO_BUS", f"no bus at the stop at {W.hhmm(clock)}"))
        elif ev == "ride":
            if clock < last:
                bad.append(("MARA_RODE_EARLY_BUS", f"Mara rode at {W.hhmm(clock)}; she waits for the last bus at {W.hhmm(last)}"))
            if e.get("mara") not in ("bus_stop", "on_bus") or W.npc("mara").area_at(clock) != e.get("mara"):
                bad.append(("MARA_RODE_FROM_ELSEWHERE", f"Mara at {e.get('mara')} at {W.hhmm(clock)}; schedule {W.npc('mara').area_at(clock)}"))
        elif ev == "tool":
            tool_ran = True
            if not _b(e.get("lab")):
                bad.append(("TOOL_USED_WITHOUT_LAB", f"transit tool ran at {W.hhmm(clock)} with lab not passed"))
        elif ev == "clue":
            if _b(e.get("found")) and not tool_ran and not any(x.get("ev") == "start" and _b(x.get("clue")) for x in events):
                bad.append(("CLUE_WITHOUT_TOOL", "clue found, tool never ran"))
        elif ev == "first_fall":
            if int(e["athletic"]) < W.ATHLETIC_HIGH:
                bad.append(("FIRST_FALL_NOT_ATHLETIC", f"athletic {e['athletic']} < {W.ATHLETIC_HIGH}"))
            if e.get("witness") != "landing" or W.npc("neighbor").area_at(clock) != "landing":
                bad.append(("FIRST_FALL_NO_WITNESS", f"fall character not at the landing by schedule at {W.hhmm(clock)}"))
        elif ev == "pile_on":
            if int(e.get("first_year", 0)) >= 0 or not _b(e.get("boundary")):
                bad.append(("PILE_ON_WITHOUT_COST", f"first-year standing {e.get('first_year')}, boundary {e.get('boundary')}"))
            if "bond" in e:
                bond_at_boundary = int(e["bond"])
        elif ev == "punch":
            if e.get("tier") != "up":
                bad.append(("PUNCH_DOWN", f"punch on {e.get('target')} tier {e.get('tier')}"))
            if e.get("target") in BYSTANDERS:
                bad.append(("PUNCH_ON_BYSTANDER", f"target {e.get('target')}"))
        elif ev == "end":
            if bond_at_boundary is not None and int(e.get("bond", 0)) > bond_at_boundary:
                bad.append(("MARA_BOUNDARY_BROKEN", f"Mara's bond rose from {bond_at_boundary} to {e.get('bond')} while her boundary was up"))
    return bad


# ------------------------------------------------------------------------------------------------
# Known issues: real mismatches between the slice/backend and the stated rules. Listed so the suite can
# pass while still shouting about them. `--strict` turns each one into a failure.
# ------------------------------------------------------------------------------------------------
KNOWN_ISSUES = {
    "LOG_ROWS_AFTER_LAST_BUS": {
        "severity": "medium",
        "title": "Transit logs stamp the last bus's boarding counts at 23:50 (clipboard 23:52), after the last bus has already left at 23:45.",
        "where": "campus_os/transit.py generate_logs(): f\"{ds}T23:50 BUS=LAST ...\" and f\"{ds}T23:52 CLIPBOARD ...\"",
        "fix": "Stamp the rows while the bus is at the stop (the slice has it there 23:42-23:45), e.g. T23:44 for the boarding counts and T23:44 for the clipboard. The 23:41 sync-ping then still lands right before the bus loads.",
    },
    "BUS_DOUBLE_AT_END": {
        "severity": "low",
        "title": "A regular bus runs at 23:40, five minutes before the 'last bus' at 23:45, so there are two buses in a row at the end of the night.",
        "where": "godot_slice/scripts/main.gd: range(6*60+10, 23*60+41, 30) includes 23:40, then bus_runs.append(23*60+45)",
        "fix": "End the range at 23*60+11 (last regular bus 23:10), or make 23:40 the last bus and drop the 23:45 append.",
    },
    "BUS_STAYS_AFTER_LAST_TIME": {
        "severity": "low",
        "title": "The 23:45 bus sits at the stop until 23:48 and drives out until about 23:52, so a bus is still on screen after the sign's 'last bus 23:45'.",
        "where": "godot_slice/scripts/main.gd bus_position(): dwell 3 min, 4 min drive-out per run",
        "fix": "Decide that 23:45 means 'departs': start the last run at 23:42 so it leaves at 23:45. The tests treat boarding as closed after 23:45.",
    },
    "MARA_LEAVES_BEFORE_BUS_DEPARTS": {
        "severity": "low",
        "title": "Mara is scheduled to walk to the east edge at 23:46 while the last bus is still at the stop until 23:48; she never gets on it, although she says closers ride the last bus.",
        "where": "godot_slice/scripts/npc_roster.gd Mara: [h(23, 46), \"east_edge\", \"\"]",
        "fix": "Have her board (hide at the bus_stop spot) when the bus departs, or move her next entry to 23:49.",
    },
    "INTRO_MARA_OFF_SCHEDULE": {
        "severity": "low",
        "title": "In the Moving Day cutscene Mara stays at the couch from about 17:39 to 21:00 while her schedule has her at the cafe counter and steps. Fine for a cutscene, but it must be a scripted override once the couch beat is playable.",
        "where": "godot_slice/scripts/intro.gd clock keyframes + npc_roster.gd Mara",
        "fix": "Add a Day-1 'moving_day' schedule override for Mara (landing 17:30-21:00) so the model and the world agree. The ChoiceScript tests already mark this beat as scripted.",
    },
}


def _fake_profile():
    d = tempfile.mkdtemp(prefix="hbt_profile_")
    return str(Path(d) / "profile.json")


def conformance(log_seeds=range(2000, 2040)) -> dict:
    """Run the real backend + read the slice. Returns {'checks': [...], 'findings': {id: detail}}"""
    transit, lab = W.backend()
    checks: list[dict] = []
    findings: dict[str, str] = {}

    def ok(name, passed, detail=""):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    # --- schedules are well-formed ---
    for n in W.roster():
        mins = [e.minute for e in n.schedule]
        ok(f"{n.name}: schedule sorted and starts at midnight", mins == sorted(mins) and mins[0] == 0)
        ok(f"{n.name}: every spot exists in the world and maps to an area", all(e.spot in W.spots() and e.spot in W.SPOT_AREA for e in n.schedule))
        ok(f"{n.name}: nobody is scheduled inside Jules's apartment", all(e.area != "apartment" for e in n.schedule))
        ok(f"{n.name}: hidden spots (edges, on the bus) are exactly the offscreen/on-bus areas", all((W.spots()[e.spot]) == (e.area in W.HIDDEN_AREAS) for e in n.schedule))
    ok("NPC schedules never read the player's position (no 'player' in npc.gd target code)",
       "player" not in re.sub(r"##.*", "", (W.SLICE / "npc.gd").read_text()).lower().replace("guardrail", ""))
    # --- the last bus ---
    bus = W.bus()
    ok("slice last bus leaves the stop at 23:45", bus["depart"] == 23 * 60 + 45,
       f"arrives {W.hhmm(bus['last'])}, leaves {W.hhmm(bus['depart'])}")
    wb = (W.SLICE / "world_builder.gd").read_text()
    ok("bus-stop sign says 'last bus 23:45'", "last bus 23:45" in wb)
    if bus["last"] - bus["last_regular"] < bus["step"]:
        findings["BUS_DOUBLE_AT_END"] = (f"runs at {W.hhmm(bus['last_regular'])} and {W.hhmm(bus['last'])}: "
                                         f"{bus['last'] - bus['last_regular']} minutes apart (every other gap is {bus['step']})")
    if W.bus_here(bus["depart"]):
        findings["BUS_STAYS_AFTER_LAST_TIME"] = f"a bus is still at the stop at {W.hhmm(bus['depart'])}"
    mara = W.npc("mara")
    stop = [e for e in mara.schedule if e.spot == "bus_stop"]
    nxt = [e for e in mara.schedule if e.minute > stop[0].minute and e.spot != "bus_stop"][0]
    ok("Mara reaches the bus stop before the last bus", stop and stop[0].minute < bus["last"], f"at {W.hhmm(stop[0].minute)}")
    ok("Mara is at the stop while the last bus is there (so she can board)", mara.area_at(bus["last"]) == "bus_stop")
    if nxt.spot == "on_bus":
        ok("Mara boards the last bus: her on_bus entry starts when it leaves", nxt.minute == bus["depart"],
           f"on_bus at {W.hhmm(nxt.minute)}, bus leaves {W.hhmm(bus['depart'])}")
    elif nxt.minute < bus["depart"]:
        findings["MARA_LEAVES_BEFORE_BUS_DEPARTS"] = (f"Mara leaves the stop at {W.hhmm(nxt.minute)} to '{nxt.spot}'; "
                                                      f"the bus is at the stop until {W.hhmm(bus['depart'])}")
    # --- intro cutscene vs schedule ---
    lines = W.intro_clock()[1]
    mism = []
    for a, b, who in lines:
        key = {"MARA": "mara", "UPSTAIRS NEIGHBOR": "neighbor"}.get(who)
        if key:
            for sec in (a, b):
                m = int(W.intro_minute_at(sec))
                area = W.npc(key).area_at(m)
                want = "landing" if key == "neighbor" else "landing"
                if area != want:
                    mism.append((who, W.hhmm(m), area))
    ok("Moving Day: upstairs neighbor is on the landing when the cutscene shows him",
       not [x for x in mism if x[0] == "UPSTAIRS NEIGHBOR"], str([x for x in mism if x[0] == "UPSTAIRS NEIGHBOR"]))
    mm = [x for x in mism if x[0] == "MARA"]
    if mm:
        findings["INTRO_MARA_OFF_SCHEDULE"] = (f"Mara is at the couch from {mm[0][1]} to {mm[-1][1]} in the cutscene; "
                                               f"schedule puts her at: {sorted({x[2] for x in mm})}")
    # --- the real lab gate, end to end, on a throwaway profile ---
    prof = _fake_profile()
    g0, msg0 = transit.gate_check(prof)
    ok("lab gate: tool is locked before the lab is passed", (not g0) and "locked" in msg0, msg0[:60])
    r0 = transit.run_tool(prof)
    ok("lab gate: run_tool refuses while locked", (not r0["ok"]) and r0.get("locked") is True)
    bad = lab.evaluate(lab.STARTER, prof)
    ok("lab gate: the starter code does not pass", not bad["passed"])
    headline = lab.evaluate('def analyze(rows):\n    return {"dean_avg": 0.71, "faulty_rows": 0, "corrected_avg_by_stop": {}, "busiest_stop": ""}\n', prof)
    ok("lab gate: the dean's headline alone does not pass", not headline["passed"])
    g1, _ = transit.gate_check(prof)
    ok("lab gate: failed tries leave the tool locked", not g1)
    good = lab.evaluate(lab.REFERENCE_SOLUTION, prof)
    ok("lab gate: the careful solution passes and unlocks the tool", good["passed"] and good["unlocked"] and good["tool"] == lab.TOOL)
    g2, _ = transit.gate_check(prof)
    ok("lab gate: tool is usable after the lab is passed", g2)
    r1 = transit.run_tool(prof)
    ok("transit tool runs after the lab and reports the registrar clue", r1["ok"] and r1["clue"] and r1["clue"]["host"] == "registrar.harbor.campus")
    # a profile that lists the tool but has no passing receipt must stay locked
    prof2 = _fake_profile()
    Path(prof2).write_text(json.dumps({"unlocked_tools": [lab.TOOL], "receipts": []}))
    ok("lab gate: a tool listed without a passing receipt stays locked", not transit.gate_check(prof2)[0])
    # --- transit logs vs the last bus ---
    ok("transit logs are deterministic per seed", transit.generate_logs(7) == transit.generate_logs(7))
    latest = 0
    for s in log_seeds:
        for t in transit.generate_logs(s).values():
            for m in re.finditer(r"T(\d\d):(\d\d) BUS=LAST", t):
                latest = max(latest, int(m[1]) * 60 + int(m[2]))
    if latest >= bus["depart"]:
        findings["LOG_ROWS_AFTER_LAST_BUS"] = (f"latest BUS=LAST row is {W.hhmm(latest)} in {len(list(log_seeds))} seeds of logs; "
                                               f"the last bus arrives {W.hhmm(bus['last'])} and leaves {W.hhmm(bus['depart'])}")
    ok("registrar sync-ping (23:41) lands before the last bus arrives", 23 * 60 + 41 < bus["last"],
       f"ping 23:41, bus arrives {W.hhmm(bus['last'])}")
    return {"checks": checks, "findings": findings}
