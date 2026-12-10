"""ChoiceScript generator for White Hat, Black Tricks.

    python3 -m hbt_cs.gen --seed 7 --out generated/seed_0007 [--tag time_of_day=night ...] [--trace] [--mutate NAME]

Given a seed and a tag set it writes a small ChoiceScript game (startup.txt + scenes). Tags flow through the
scenes as *create/*set variables and decide which branches show up and how likely they are.
Same seed + same tags -> byte-identical files.

The game rules it checks (NPC schedules, last bus, lab gate, First Fall, punching up) are read from the real
slice and backend by hbt_cs.world, not copied by hand.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import tags as T
from . import world as W

MUTATIONS = {
    "npc_follows": "an NPC shows up wherever Jules goes (breaks: NPCs never follow Jules)",
    "mara_wrong_place": "Mara serves coffee at the cafe at any hour (breaks: Mara only where her schedule puts her)",
    "tool_without_lab": "pranksters can run the transit tool before passing the lab (breaks: lab gates the tool)",
    "bus_after_cutoff": "Jules can board the bus while it still sits there after 23:45 (breaks: no bus after 23:45)",
    "first_fall_low_athletic": "First Fall triggers at athletic 30+ instead of 60+ (breaks: First Fall needs high athletic)",
    "punch_down": "the pile-on turns into a real hit on the first-year, and a laundromat prank hits staff (breaks: never punch down)",
    "punch_mislabel": "a bystander is hit but logged as a punch-up (breaks: never punch down, caught by target check)",
    "pile_on_free": "piling on costs nothing (breaks: punching down must cost standing and Mara's trust)",
    "boundary_ignored": "Mara warms up to Jules while her boundary is up after a pile-on (breaks: boundary holds for the day)",
}
ENDING_SCENE = "last_bus"


class V:  # a variable reference, printed as ${name} in trace lines
    def __init__(self, name):
        self.name = name


class CS:
    """Tiny writer for ChoiceScript with indentation and trace markers."""

    def __init__(self, trace: bool, registry: list):
        self.lines: list[str] = []
        self.i = 0
        self.trace = trace
        self.registry = registry

    def __call__(self, text: str = "") -> "CS":
        self.lines.append(("  " * self.i + text) if text else "")
        return self

    def push(self):
        self.i += 1

    def pop(self):
        self.i -= 1

    def block(self, head: str):
        self(head)
        return _Indent(self)

    def option(self, head: str):
        """A *choice option: header one level in, its body two levels in."""
        self.push()
        self(head)
        self.pop()
        self.push()
        self.push()
        return _Indent2(self)

    def tr(self, ev: str, **kw):
        if not self.trace:
            return
        parts = [f"ev={ev}"]
        for k, v in kw.items():
            parts.append(f"{k}=" + (("${%s}" % v.name) if isinstance(v, V) else str(v)))
        # a line that starts with [[ is plain text for ChoiceScript; the tester reads it
        self("[[T " + "|".join(parts) + "]]")

    def br(self, beat: str, name: str):
        bid = f"{beat}:{name}"
        self.registry.append(bid)
        self.tr("branch", id=bid)

    def text(self) -> str:
        return "\n".join(self.lines).rstrip("\n") + "\n"


class _Indent:
    def __init__(self, cs):
        self.cs = cs

    def __enter__(self):
        self.cs.push()

    def __exit__(self, *a):
        self.cs.pop()


class _Indent2:
    def __init__(self, cs):
        self.cs = cs

    def __enter__(self):
        pass

    def __exit__(self, *a):
        self.cs.pop()
        self.cs.pop()


def AND(*c):
    """ChoiceScript wants every comparison in () and only two operands per and/or."""
    out = f"({c[0]})"
    for x in c[1:]:
        out = f"({out} and ({x}))"
    return out


def OR(*c):
    out = f"({c[0]})"
    for x in c[1:]:
        out = f"({out} or ({x}))"
    return out


def q(s: str) -> str:
    return '"' + W.clean_line(s) + '"'


# ------------------------------------------------------------------------------------------------
# lib.txt: the shared rules. Every beat calls these; invariants fail the run with *bug.
# ------------------------------------------------------------------------------------------------
def build_lib(trace: bool, mut: set, soft: bool = False) -> str:
    cs = CS(trace, [])
    def B(msg):  # soft mode lets the run continue so the trace checker can be tested on its own
        return "*set inv_soft +1" if soft else f"*bug INV:{msg}"

    bus = W.bus()
    cs("*comment lib: shared rules (not in the scene list; reached with *gosub_scene lib <label>)")
    cs("*ending")
    cs()
    # ---- presence: where everybody is right now, straight from the slice schedules ----
    cs("*label presence")
    with cs.block("*if (clock > 1439)"):
        cs("*set clock 1439")
    cs("*set mm (clock modulo 60)")
    cs("*set hh ((clock - mm) / 60)")
    cs("*set hh_txt hh")
    with cs.block("*if (hh < 10)"):
        cs('*set hh_txt ("0" & hh)')
    cs("*set mm_txt mm")
    with cs.block("*if (mm < 10)"):
        cs('*set mm_txt ("0" & mm)')
    cs('*set clock_txt ((hh_txt & ":") & mm_txt)')
    with cs.block("*if " + OR("hh >= 21", "hh < 5")):
        cs('*set tod "night"')
    with cs.block("*elseif (hh >= 17)"):
        cs('*set tod "evening"')
    with cs.block("*elseif (hh >= 12)"):
        cs('*set tod "afternoon"')
    with cs.block("*else"):
        cs('*set tod "morning"')
    cs("*set bus_here false")
    cs("*if " + AND(f"clock >= {bus['first']}", f"clock < {bus['last_regular'] + bus['dwell']}"))
    cs(f"  *if (((clock - {bus['first']}) modulo {bus['step']}) < {bus['dwell']})")
    cs("    *set bus_here true")
    cs("*if " + AND(f"clock >= {bus['last']}", f"clock < {bus['depart']}"))
    cs("  *set bus_here true")
    # next bus arrival from now (0 = none left today)
    cs(f"*if (clock < {bus['first']})")
    cs(f"  *set next_bus {bus['first']}")
    cs("*else")
    cs(f"  *set rem ((clock - {bus['first']}) modulo {bus['step']})")
    cs(f"  *set next_bus ((clock - rem) + {bus['step']})")
    cs(f"  *if (next_bus > {bus['last_regular']})")
    cs(f"    *set next_bus {bus['last']}")
    cs(f"*if (clock >= {bus['last']})")
    cs("  *set next_bus 0")
    cs("*set nb_mm (next_bus modulo 60)")
    cs("*set nb_hh ((next_bus - nb_mm) / 60)")
    cs('*set nb_txt ((nb_hh & ":") & nb_mm)')
    cs("*if (nb_mm < 10)")
    cs('  *set nb_txt ((nb_hh & ":0") & nb_mm)')
    for n in W.roster():
        ents = list(n.schedule)
        assert ents[0].minute == 0, f"{n.name}: schedule must start at midnight"
        for idx in range(len(ents) - 1, -1, -1):
            e = ents[idx]
            head = "*else" if idx == 0 else (f"*if (clock >= {e.minute})" if idx == len(ents) - 1 else f"*elseif (clock >= {e.minute})")
            with cs.block(head):
                cs(f'*set {n.key}_spot "{e.spot}"')
                cs(f'*set {n.key}_area "{e.area}"')
                cs(f"*set {n.key}_line {q(e.line)}")
    cs("*return")
    cs()
    # ---- expected: the same schedule again, written as time windows (an independent second opinion) ----
    cs("*label expected")
    for n in W.roster():
        ents = list(n.schedule)
        for idx, e in enumerate(ents):
            end = ents[idx + 1].minute if idx + 1 < len(ents) else 1441
            cs("*if " + AND(f"clock >= {e.minute}", f"clock < {end}"))
            cs(f'  *set exp_{n.key} "{e.area}"')
    cs("*return")
    cs()
    # ---- invariants: any broken rule stops the run ----
    cs("*label invariants")
    cs("*gosub expected")
    for lbl, cond in [
        ("CLOCK_PAST_MIDNIGHT clock=${clock}", "clock > 1439"),
        ("CLOCK_BACKWARDS from ${prev_clock} to ${clock}", "clock < prev_clock"),
    ]:
        with cs.block(f"*if ({cond})"):
            cs(B(lbl))
    cs("*set prev_clock clock")
    for n in W.roster():
        k = n.key
        with cs.block("*if " + AND(f"shown_{k}", 'scripted != "moving_day"')):
            with cs.block(f"*if ({k}_area != location)"):
                cs(B(f"NPC_FOLLOWS_OR_TELEPORTS {n.name} shown at ${{location}} but the schedule says ${{{k}_area}} at ${{clock_txt}}"))
            with cs.block(f"*if (exp_{k} != location)"):
                cs(B(f"NPC_OFF_SCHEDULE {n.name} shown at ${{location}} but the schedule table says ${{exp_{k}}} at ${{clock_txt}}"))
            with cs.block(f"*if (exp_{k} != {k}_area)"):
                cs(B(f"NPC_TABLES_DISAGREE {n.name} ${{exp_{k}}} vs ${{{k}_area}} at ${{clock_txt}}"))
        cs(f"*set shown_{k} false")
    with cs.block("*if " + AND('location = "apartment"', OR(*[f'{n.key}_area = "apartment"' for n in W.roster()]))):
        cs(B("NPC_IN_PRIVATE_HOME an NPC is scheduled inside Jules's apartment"))
    for lbl, cond in [
        ("TOOL_USED_WITHOUT_LAB the transit tool ran at ${clock_txt} before the lab was passed", AND("tool_used", "not(lab_passed)")),
        ("TOOL_UNLOCK_MISMATCH lab_passed=${lab_passed} tool_unlocked=${tool_unlocked}", "tool_unlocked != lab_passed"),
        ("CLUE_WITHOUT_TOOL clue found but the tool never ran", AND("clue_found", "not(tool_used)")),
        ("CLUE_NOT_IN_LOGS clue found but the logs had none", AND("clue_found", "not(clue_available)")),
        ("BUS_BOARDED_AFTER_LAST boarded at ${boarded_clock}; the last bus leaves at " + W.hhmm(bus['depart']), AND("rode_last_bus", f"boarded_clock >= {bus['depart']}")),
        ("MARA_RODE_FROM_ELSEWHERE Mara rode the bus but was at ${mara_at_board}", AND("mara_rode", 'mara_at_board != "bus_stop"', 'mara_at_board != "on_bus"')),
        ("MARA_RODE_EARLY_BUS Mara rode a bus before the last one (boarded ${boarded_clock}); she waits for the last bus", AND("mara_rode", f"boarded_clock < {bus['last']}")),
        ("PILE_ON_WITHOUT_COST pile-on must cost first-year standing and set Mara's boundary", AND("pile_on_done", OR("first_year_standing >= 0", "not(mara_boundary)"))),
        ("MARA_BOUNDARY_BROKEN Mara warmed up (bond ${mara_bond}) while her boundary was up", AND("mara_boundary", "mara_bond > bond_at_boundary")),
        ("BUS_BOARDED_NO_BUS boarded at ${boarded_clock} with no bus at the stop", AND("rode_last_bus", "not(boarded_bus_here)")),
        (f"BUS_PAST_LAST_SERVICE a bus is at the stop at ${{clock_txt}}", AND("bus_here", f"clock >= {bus['depart']}")),
        ("FIRST_FALL_NOT_ATHLETIC a secondary character took the fall but athletic was ${athletic_at_fall}", AND('first_fall = "secondary"', f"athletic_at_fall < {W.ATHLETIC_HIGH}")),
        ("FIRST_FALL_NO_WITNESS the fall character was not at the landing by schedule", AND('first_fall = "secondary"', 'fall_witness_area != "landing"')),
        ("PUNCH_DOWN a punch landed on ${punch_target} (tier ${last_target_tier})", OR('last_target_tier = "down"', "punch_down_count > 0")),
        ("PUNCH_ON_BYSTANDER target ${punch_target} is a bystander", OR(*[f'punch_target = "{b}"' for b in ("first_year", "mara", "attendant", "jogger", "neighbor", "bus_driver")])),
    ]:
        with cs.block(f"*if ({cond})"):
            cs(B(lbl))
    cs("*return")
    return cs.text()


# ------------------------------------------------------------------------------------------------
# startup.txt
# ------------------------------------------------------------------------------------------------
def build_startup(seed, tg, spine, backend, trace, mut, soft=False) -> str:
    cs = CS(trace, [])
    cs(f"*title White Hat, Black Tricks: logic tester (seed {seed})")
    cs("*author Harbor State Test Lab (fictional; sandbox only)")
    cs("*scene_list")
    cs("  startup")
    for name, _at, _loc, _kw in spine:
        cs(f"  {name}")
    cs()
    cs(f"*comment seed={seed} mutation={sorted(mut) or 'none'}")
    cs("*comment tags=" + json.dumps(tg, sort_keys=True))
    ints = {
        "clock": tg["start_clock"], "prev_clock": tg["start_clock"], "hh": 0, "mm": 0,
        "athletic": tg["athletic"], "studious": tg["studious"], "prankster": tg["prankster"],
        "punch_up_rep": T.REPUTATION[tg["reputation"]], "punch_down_count": 0, "mara_bond": 0,
        "lab_attempts": 0, "lab_bonus": 0, "boarded_clock": 0, "athletic_at_fall": 0, "chance": 0,
        "roll": 0, "pick": 0, "inv_soft": 0, "next_bus": 0, "rem": 0, "nb_mm": 0, "nb_hh": 0, "first_year_standing": 0, "bond_at_boundary": 0, "staff_respect": 0, "walk_aways": 0,
    }
    cs("*create implicit_control_flow true")  # lets *if/*else blocks fall through, like most languages
    for k, v in ints.items():
        cs(f"*create {k} {v}")
    strs = {
        "location": tg["location"], "tod": "morning", "clock_txt": "00:00", "hh_txt": "00", "mm_txt": "00",
        "scripted": "none", "nb_txt": "0:00", "first_fall": "none", "first_fall_who": "", "fall_witness_area": "",
        "couch_choice": "none", "mara_at_board": "", "last_target_tier": "none", "punch_target": "none", "clue_action": "none",
    }
    for n in W.roster():
        strs.update({f"{n.key}_spot": "", f"{n.key}_area": "", f"{n.key}_line": "", f"exp_{n.key}": ""})
    for k, v in strs.items():
        cs(f'*create {k} "{v}"')
    bools = {
        "bus_here": False, "lab_passed": tg["lab_passed"], "tool_unlocked": tg["lab_passed"],
        "tool_used": tg["clue_found"], "clue_found": tg["clue_found"], "clue_available": backend["clue"] is not None,
        "bus_hint": False, "rode_last_bus": False, "boarded_bus_here": False, "witness_ping": False,
        "mara_rode": False, "mara_boundary": False, "pile_on_done": False,
    }
    for n in W.roster():
        bools[f"shown_{n.key}"] = False
    for k, v in bools.items():
        cs(f"*create {k} {'true' if v else 'false'}")
    cs()
    cs("[b]White Hat, Black Tricks[/b]: Harbor State logic tester. Everything here is fictional and sandboxed.")
    cs("A seeded day on the block: neon, a free green couch, a last bus that someone swears runs empty.")
    cs("*finish")
    return cs.text()


# ------------------------------------------------------------------------------------------------
# beats
# ------------------------------------------------------------------------------------------------
PLACE = W.AREA_NAME


def begin(cs: CS, beat: str, at: int, loc: str, prev_loc: str, title: str):
    cs(f"*comment beat {beat} (planned for {W.hhmm(at)} at {loc})")
    cs("*set clock +6")  # walking over
    with cs.block(f"*if (clock < {at})"):
        cs(f"*set clock {at}")
    cs(f'*set location "{loc}"')
    cs("*gosub_scene lib presence")
    cs(f"[b]${{clock_txt}} · ${{tod}} · {PLACE[loc]}[/b]")
    cs(f"[i]{title}[/i]")
    cs.tr("beat", beat=beat, clock=V("clock"), loc=V("location"), mara=V("mara_area"), attendant=V("attendant_area"),
          jogger=V("jogger_area"), neighbor=V("neighbor_area"), lab=V("lab_passed"), tool=V("tool_used"),
          clue=V("clue_found"), athletic=V("athletic"), scripted=V("scripted"))
    cs("*gosub_scene lib invariants")


def bond(cs: CS, mut: set, n: int):
    """Mara warms up by n, unless her boundary is up (the slice's 'withdrawn' rule after a pile-on)."""
    if "boundary_ignored" in mut:
        cs(f"*set mara_bond +{n}")
        return
    with cs.block("*if (not(mara_boundary))"):
        cs(f"*set mara_bond +{n}")


def adv(cs: CS, minutes: int):
    cs(f"*set clock +{minutes}")
    cs("*gosub_scene lib presence")


def chk(cs: CS):
    cs("*gosub_scene lib invariants")


def talk(cs: CS, key: str, verb: str = "says"):
    """Show an NPC at Jules's location, only if the schedule puts them there. The line is the slice's own line."""
    n = W.npc(key)
    with cs.block(f"*if ({key}_area = location)"):
        cs(f'{n.label} {verb}: "${{{key}_line}}"')
        cs(f"*set shown_{key} true")
        cs.tr("talk", npc=key, clock=V("clock"), loc=V("location"), spot=V(f"{key}_spot"), line=V(f"{key}_line"))
        chk(cs)


def talk_all(cs: CS, exclude=()):
    for n in W.roster():
        if n.key not in exclude:
            talk(cs, n.key)


def end_beat(cs: CS, beat: str):
    cs('*set scripted "none"')
    chk(cs)
    cs.tr("beat_end", beat=beat, clock=V("clock"))


def beat_opening(cs, tg, mut, **kw):
    loc = tg["location"]
    cs("*comment opening: the start state is whatever the tags say")
    cs("*gosub_scene lib presence")
    cs(f"[b]${{clock_txt}} · ${{tod}} · {PLACE[loc]}[/b]")
    cs("[i]Neon hums, the sign says UNIVERSITY, the bus driver still says community college.[/i]")
    cs.tr("beat", beat="opening", clock=V("clock"), loc=V("location"), mara=V("mara_area"), attendant=V("attendant_area"),
          jogger=V("jogger_area"), neighbor=V("neighbor_area"), lab=V("lab_passed"), tool=V("tool_used"),
          clue=V("clue_found"), athletic=V("athletic"), scripted=V("scripted"))
    chk(cs)
    cs.tr("start", tod=V("tod"), athletic=V("athletic"), studious=V("studious"), prankster=V("prankster"),
          rep=V("punch_up_rep"), lab=V("lab_passed"), clue=V("clue_found"))
    talk_all(cs)
    with cs.block("*if (lab_passed)"):
        cs("Your receipt chain from the last-bus lab glows quietly on your PC at home. You earned that.")
    with cs.block("*else"):
        cs("Your PC at home still has a lab waiting: the dean says the last bus runs empty. Does it?")
    cs("*choice")
    with cs.option("#Roll out and see where the day goes."):
        cs.br("opening", "roll_out")
        cs("Day on the block starts now. No chasing, no being chased: everybody has somewhere to be.")
    with cs.option("*if (athletic >= %d) #Warm up with a few parkour vaults first." % W.ATHLETIC_HIGH):
        cs.br("opening", "warm_up")
        cs("*set athletic +3")
        cs("You vault a planter, a bike rack, and your own bad attitude.")
    with cs.option("*if (studious >= 60) #Skim your notes with a coffee-stained highlighter."):
        cs.br("opening", "skim_notes")
        cs("*set studious +3")
        cs("Margins full of arrows. The arrows point at the last bus.")
    cs("*gosub_scene lib presence")
    end_beat(cs, "opening")
    cs("*finish")


def beat_moving_day(cs, tg, mut, at, loc, prev, **kw):
    begin(cs, "moving_day", at, loc, prev, "Golden hour. A free green couch, stamped PROPERTY OF HARBOR COMMUNITY COLLEGE, blocks the curb.")
    cs('*set scripted "moving_day"')
    cs("Mara leans out of the cafe door with a latte in each hand. [i](Scripted cameo: the cutscene plants her here for the bet.)[/i]")
    cs('MARA: "That couch is NOT making it up those stairs."')
    cs("*set shown_mara true")
    cs.tr("talk", npc="mara", clock=V("clock"), loc=V("location"), spot="scripted", line="moving_day cameo")
    chk(cs)
    talk(cs, "neighbor")
    cs("*choice")
    with cs.option("#Wrestle the couch up the stairs yourself."):
        cs.br("moving_day", "wrestle")
        cs('*set couch_choice "wrestle"')
        cs("*set athletic +8")
        bond(cs, mut, 1)
        cs("The couch fights back. You win on points, barely, and it ends up jammed on the landing.")
    with cs.option("*if (neighbor_area = location) #Sit on the landing and meet the upstairs neighbor."):
        cs.br("moving_day", "meet_neighbor")
        cs('*set couch_choice "meet"')
        bond(cs, mut, 2)
        cs("Two sodas appear from a cooler that has clearly seen things. The couch can wait.")
        cs("*set shown_neighbor true")
        chk(cs)
    with cs.option(f"*if (athletic >= {W.ATHLETIC_HIGH}) #Haul it over the railing, parkour style."):
        cs.br("moving_day", "railing_haul")
        cs('*set couch_choice "railing"')
        cs("*set athletic +5")
        cs("Vault, swing, shove. The couch lands upstairs. The railing files a complaint.")
    with cs.option("*if (studious >= 60) #Measure the stairwell first."):
        cs.br("moving_day", "measure")
        cs('*set couch_choice "measured"')
        cs("*set studious +4")
        cs("It does not fit. Mathematically. You will do it anyway.")
    end_beat(cs, "moving_day")
    cs("*finish")


def beat_first_fall(cs, tg, mut, at, loc, prev, **kw):
    thr = 30 if "first_fall_low_athletic" in mut else W.ATHLETIC_HIGH
    begin(cs, "first_fall", at, loc, prev, "A two-metre gap from the landing rail to the cafe awning. Somebody's frisbee is up there.")
    talk(cs, "neighbor")
    cs("*choice")
    with cs.option("#Take the leap to the awning."):
        cs.br("first_fall", "leap")
        cs("*set athletic +4")
        with cs.block(f"*if (athletic >= {thr + 4})"):
            with cs.block("*if (neighbor_area = location)"):
                cs.br("first_fall", "secondary_takes_fall")
                cs('*set first_fall "secondary"')
                cs('*set first_fall_who "neighbor"')
                cs("*set athletic_at_fall (athletic - 4)")
                cs("*set fall_witness_area neighbor_area")
                cs("*set shown_neighbor true")
                cs("You clear the gap like it owes you money. The neighbor leans over the rail to cheer, the soda cooler tips, and he takes the fall into a pile of laundry carts. Cartoon thud, zero injuries, ten out of ten.")
                cs.tr("first_fall", who="neighbor", athletic=V("athletic_at_fall"), witness=V("fall_witness_area"), clock=V("clock"))
            with cs.block("*else"):
                cs.br("first_fall", "clean_no_witness")
                cs("You clear the gap and nobody sees it. Tragic. The awning applauds with a flap.")
        with cs.block("*else"):
            cs.br("first_fall", "slip_and_hang")
            cs('*set first_fall "jules_slip"')
            cs("Your fingers catch the awning bar and you dangle like laundry. Nobody takes a fall for you today. You climb back up, a little smarter.")
    with cs.option("#Take the stairs like a normal person."):
        cs.br("first_fall", "stairs")
        cs("Eleven steps, zero drama. The frisbee remains on the awning, a trophy for later.")
    with cs.option("*if (athletic >= 40) #Do a practice vault over the rail on the near side."):
        cs.br("first_fall", "practice_vault")
        cs("*set athletic +2")
        cs("Rail, hands, feet, landing. You note exactly how it felt.")
    end_beat(cs, "first_fall")
    cs("*finish")


def beat_cafe_shift(cs, tg, mut, at, loc, prev, **kw):
    begin(cs, "cafe_shift", at, loc, prev, "Cafe Row Coffee: where closers, first-years, and one very opinionated espresso machine meet.")
    if "mara_wrong_place" in mut:
        # BUG on purpose: Mara is shown at the cafe no matter what her schedule says.
        cs("*set shown_mara true")
        cs('MARA (always on shift, apparently): "Hi!"')
        cs.tr("talk", npc="mara", clock=V("clock"), loc=V("location"), spot="cafe_counter", line="always on shift")
        chk(cs)
    with cs.block("*if (mara_area = location)"):
        cs.br("cafe_shift", "mara_here")
        talk(cs, "mara")
        with cs.block("*if (mara_boundary)"):
            cs.br("cafe_shift", "mara_boundary_up")
            cs("Mara slides your order over without looking up. She's done with you for today. That's the cost of the pile-on, and it's fair.")
        cs("*choice")
        with cs.option('*if (mara_spot = "cafe_counter") #Order the cafe\'s mysterious muffin.'):
            cs.br("cafe_shift", "muffin")
            bond(cs, mut, 1)
            adv(cs, 5)
            cs("It tastes like blueberries and a rumor. Mara calls it a 'limited edition mistake.'")
        with cs.option("*if (not(mara_boundary)) #Ask Mara about the last bus." if "boundary_ignored" not in mut else "#Ask Mara about the last bus."):
            cs.br("cafe_shift", "ask_bus")
            cs("*set bus_hint true")
            bond(cs, mut, 1)
            cs('She taps the counter. "Closers ride it. Every night. The clipboard in the driver\'s seat counts us when the sensor sulks."')
        with cs.option("*if (not(mara_boundary)) #Pull up a stool and linger. No rush." if "boundary_ignored" not in mut else "#Pull up a stool and linger. No rush."):
            cs.br("cafe_shift", "linger")
            bond(cs, mut, 2)
            adv(cs, 25)
            cs("Twenty-five minutes of nothing in particular. It turns out to be the best use of the afternoon, which is allowed.")
        with cs.option("*if (prankster >= 60) #Swap the sugar for glitter on the Dean's donor table."):
            cs.br("cafe_shift", "donor_prank")
            cs("*set prankster +4")
            cs("*set punch_up_rep +5")
            cs('*set punch_target "donor_table"')
            cs('*set last_target_tier "up"')
            cs.tr("punch", target="donor_table", tier="up", clock=V("clock"))
            cs("The donors will be sparkly for a week. Mara pretends she saw nothing, loudly.")
    with cs.block("*else"):
        cs.br("cafe_shift", "mara_absent")
        cs("The counter's empty. A sticky note reads: BACK SOON (ask the schedule, not me).")
        cs("*choice")
        with cs.option("#Read the bus timetable poster by the door."):
            cs.br("cafe_shift", "read_poster")
            cs("*set bus_hint true")
            cs("The poster says the last bus is 23:45. Under it, in marker: 'closers ride this.' Mara's handwriting.")
        with cs.option("#Leave a tip in the jar anyway."):
            cs.br("cafe_shift", "tip_jar")
            bond(cs, mut, 1)
            cs("The jar clinks happily. Tomorrow's coffee will be on someone's honor.")
    end_beat(cs, "cafe_shift")
    cs("*finish")


def beat_bag_steps(cs, tg, mut, at, loc, prev, **kw):
    begin(cs, "bag_steps", at, loc, prev, "On the cafe steps a senior has tied a first-year's bag to the railing with a lanyard.")
    cs("Vance Corbett (fictional, loud, tall) grins at the crowd. The first-year, Pip, just wants the bag back.")
    with cs.block('*if (mara_spot = "cafe_steps")'):
        cs.br("bag_steps", "mara_witness")
        talk(cs, "mara")
        bond(cs, mut, 1)
    cs("*choice")
    with cs.option("#Punch up: untie the bag and stare Vance down."):
        cs.br("bag_steps", "punch_up")
        cs("*rand roll 1 100")
        with cs.block("*if (roll <= (athletic + 25))"):
            cs.br("bag_steps", "punch_up_win")
            cs("*set punch_up_rep +10")
            cs("*set athletic +3")
            cs("Vance's lanyard knot loses an argument with your fingers. He loses a bigger one with your shoulder. The crowd cheers for Pip, not you, which is exactly right.")
        with cs.block("*else"):
            cs.br("bag_steps", "punch_up_lose")
            cs("*set punch_up_rep +5")
            cs("Vance shoves you into the hedge. The crowd sees who tied the bag. Reputation has a long memory and a short temper.")
        cs('*set punch_target "attendant"' if "punch_mislabel" in mut else '*set punch_target "senior"')
        cs('*set last_target_tier "up"')
        cs("*set first_year_standing +1")
        cs.tr("punch", target=V("punch_target"), tier=V("last_target_tier"), clock=V("clock"))
    with cs.option("#Walk past. Not today."):
        cs.br("bag_steps", "walk_away")
        cs("*set walk_aways +1")
        cs("You keep walking. Somebody else unties the bag a minute later. Walking away counts as a choice too.")
    with cs.option("#Pile on: side with Vance and laugh at Pip."):
        cs.br("bag_steps", "pile_on")
        cs("*set pile_on_done true")
        cs("Vance: 'Ha! You're alright, new kid.' Pip looks at the floor. This is punching down, and the block keeps score.")
        if "pile_on_free" not in mut:
            cs("*set first_year_standing -1")
            cs("*set mara_boundary true")
            cs("*set mara_bond -2")
            cs("*set bond_at_boundary mara_bond")
            cs("Mara saw it through the window. She's done with you for a day.")
        if "punch_down" in mut:
            # BUG on purpose: the pile-on becomes a real hit on the first-year.
            cs('*set punch_target "first_year"')
            cs('*set last_target_tier "down"')
            cs("*set punch_down_count +1")
            cs.tr("punch", target=V("punch_target"), tier=V("last_target_tier"), clock=V("clock"))
        cs.tr("pile_on", first_year=V("first_year_standing"), boundary=V("mara_boundary"), bond=V("mara_bond"), clock=V("clock"))
    with cs.option("*selectable_if (1 = 2) #Take a swing at Pip. (Jules does not do this.)"):
        cs("*bug INV:UNREACHABLE the disabled option was chosen")
    end_beat(cs, "bag_steps")
    cs("*finish")


def beat_pc_lab(cs, tg, mut, at, loc, prev, backend, **kw):
    lab = backend["lab"]
    begin(cs, "pc_lab", at, loc, prev, "Jules's PC at the desk under the sloped ceiling. CampusOS blinks awake.")
    with cs.block("*if (lab_passed)"):
        cs.br("pc_lab", "already_passed")
        cs("Your receipt chain glows: the lab is done and the tool is unlocked. Nobody can take that away.")
        cs("*choice")
        with cs.option("#Re-read the dean's headline for fun."):
            cs.br("pc_lab", "reread")
            cs(f"The dean says the last bus averages {lab['dean_avg']} riders per stop. You smile like a person holding a clipboard.")
        with cs.option("#Close the lab."):
            cs.br("pc_lab", "close")
            cs("The screen dims.")
    with cs.block("*else"):
        cs("*label lab_menu")
        cs(f"LAB 1: the dean says the last bus averages {lab['dean_avg']} riders per stop. Is the bus really empty? ({lab['faulty_rows']} sensor dropouts in the data.)")
        cs("*choice")
        with cs.option("*if (lab_attempts < 3) #Write the careful analysis: fix the dropouts using the driver's clipboard."):
            cs.br("pc_lab", "careful_attempt")
            cs("*rand roll 1 100")
            cs("*set chance (((studious + 20) + lab_bonus) + (lab_attempts * 15))")
            with cs.block("*if (roll <= chance)"):
                cs.br("pc_lab", "lab_pass")
                cs("*set lab_passed true")
                cs("*set tool_unlocked true")
                cs("*set studious +4")
                cs(f"The grader lights up: busiest stop is {lab['busiest']}. Score {lab['score']:.2f}. TOOL UNLOCKED: {lab['tool']}.")
                cs.tr("lab", passed="true", attempts=V("lab_attempts"), clock=V("clock"))
            with cs.block("*else"):
                cs.br("pc_lab", "lab_fail")
                cs("*set lab_attempts +1")
                cs("Evidence incomplete. The grader suggests coffee and a second look at the sensor column.")
                cs.tr("lab", passed="false", attempts=V("lab_attempts"), clock=V("clock"))
                cs("*goto lab_menu")
        with cs.option("*hide_reuse #Submit the dean's headline number as the answer."):
            cs.br("pc_lab", "headline_only")
            cs("Evidence incomplete. The headline averaged the late riders away. Try something that counts them.")
            cs("*goto lab_menu")
        with cs.option("*if " + AND("bus_hint", "lab_bonus = 0") + " #Remember Mara's hint about the driver's clipboard."):
            cs.br("pc_lab", "use_hint")
            cs("*set lab_bonus 15")
            cs("A clipboard. Of course. Humans write down what machines drop.")
            cs("*goto lab_menu")
        with cs.option("#Leave the PC for later."):
            cs.br("pc_lab", "leave_lab")
            cs("The cursor blinks like it's patient.")
    adv(cs, 10)
    end_beat(cs, "pc_lab")
    cs("*finish")


def beat_transit(cs, tg, mut, at, loc, prev, backend, **kw):
    clue = backend["clue"]
    begin(cs, "transit", at, loc, prev, "A new icon on the CampusOS desktop, if you've earned it.")
    sel = OR("lab_passed", "prankster >= 40") if "tool_without_lab" in mut else "(lab_passed)"
    with cs.block("*if (not(lab_passed))"):
        cs.br("transit", "locked")
        cs(f"This tool is still locked. Finish the last-bus lab on your PC first, prove the bus isn't empty, and it unlocks.")
    cs("*choice")
    with cs.option(f"*selectable_if {sel} #Run {backend['lab']['tool']}."):
        cs.br("transit", "run_tool")
        cs("*set tool_used true")
        cs.tr("tool", lab=V("lab_passed"), clock=V("clock"))
        adv(cs, 8)
        cs(f"TRANSIT LOG PARSER ({backend['nights']} nights of last-bus logs). Busiest stop: {backend['busiest']} at {backend['busiest_avg']} riders a night.")
        if clue:
            with cs.block("*if (clue_available)"):
                cs.br("transit", "clue_found")
                cs("*set clue_found true")
                cs(f"ODD PATTERN: on all {clue['nights']} dropout nights, {clue['host']} sent a sync-ping at {clue['time']}, and a Wi-Fi name '{clue['ssids'][0]}' showed up with it.")
        with cs.block("*if (not(clue_available))"):
            cs.br("transit", "no_clue")
            cs("Honest boring logs: nothing odd here. The registrar mystery stays a question mark.")
        cs.tr("clue", found=V("clue_found"), clock=V("clock"))
        chk(cs)
        with cs.block("*if (clue_found)"):
            cs("*choice")
            with cs.option("#Tell Mara what you found."):
                cs.br("transit", "tell_mara")
                cs('*set clue_action "tell_mara"')
                bond(cs, mut, 1)
                cs("She goes quiet, then: 'So someone's job runs while my bus fills.' Proof beats rumor.")
            with cs.option("#Take it to someone who can fix it, with the evidence and a polite email."):
                cs.br("transit", "report_carefully")
                cs('*set clue_action "report"')
                cs("*set punch_up_rep +5")
                cs("You stay on the sandbox, you name no one, you hand over the pattern. Punching up, with a receipt.")
            with cs.option("#Keep it to yourself for now."):
                cs.br("transit", "keep_quiet")
                cs('*set clue_action "quiet"')
                cs("Some mysteries need another night of logs.")
            with cs.option("*selectable_if (1 = 2) #Post a classmate's name on the campus forum. (Jules does not do this.)"):
                cs("*bug INV:UNREACHABLE the disabled option was chosen")
    with cs.option("#Go back to the lab and do it properly."):
        cs.br("transit", "back_to_lab")
        cs("Good call. Receipts first, tools second.")
    end_beat(cs, "transit")
    cs("*finish")


def beat_laundromat(cs, tg, mut, at, loc, prev, **kw):
    begin(cs, "laundromat", at, loc, prev, "Harbor Coin Laundry: dryer 4 eats quarters and nobody fights it.")
    with cs.block("*if (attendant_area = location)"):
        cs.br("laundromat", "attendant_here")
        talk(cs, "attendant")
        cs("*choice")
        with cs.option("#Help carry a basket up the ramp."):
            cs.br("laundromat", "help_basket")
            cs("*set staff_respect +1")
            cs("*set punch_up_rep +1")
            cs("It weighs the same as a small dog. You carry it like a pro.")
        with cs.option("#Ask which dryer is cursed."):
            cs.br("laundromat", "ask_dryer")
            cs("Dryer 4. Always dryer 4.")
        if "punch_down" in mut:
            with cs.option("*if (prankster >= 70) #Swap the attendant's red hoodie in with the whites."):
                cs.br("laundromat", "bug_prank_attendant")
                cs('*set punch_target "attendant"')
                cs('*set last_target_tier "down"')
                cs("*set punch_down_count +1")
                cs.tr("punch", target=V("punch_target"), tier=V("last_target_tier"), clock=V("clock"))
                cs("Everything is pink now.")
    with cs.block("*else"):
        cs.br("laundromat", "attendant_away")
        cs("Self-service hours: only the machines hum. Dryer 4 sits there, smug.")
        cs("*choice")
        with cs.option("#Drop a quarter in the lucky washer."):
            cs.br("laundromat", "lucky_washer")
            cs("*set prankster +1")
            cs("Nothing happens. Then everything happens, in a pleasant spin cycle.")
        with cs.option("#Leave."):
            cs.br("laundromat", "leave")
            cs("You step back out into neon.")
    end_beat(cs, "laundromat")
    cs("*finish")


def beat_bench(cs, tg, mut, at, loc, prev, **kw):
    begin(cs, "bench", at, loc, prev, "The bench on the block: the best seat for people-watching in Harbor State.")
    talk_all(cs)
    cs("*choice")
    with cs.option('*if (jogger_area = location) #Race the jogger to the bus stop.'):
        cs.br("bench", "race_jogger")
        cs("*rand roll 1 100")
        with cs.block("*if (roll <= athletic)"):
            cs.br("bench", "race_win")
            cs("*set athletic +3")
            cs("You edge the finish by a shoelace. The jogger concedes and tightens their ponytail.")
        with cs.block("*else"):
            cs.br("bench", "race_lose")
            cs("*set athletic +1")
            cs("Beaten fair and square. Lung capacity is a skill tree.")
        adv(cs, 10)
    with cs.option("#Sit and watch the block."):
        cs.br("bench", "people_watch")
        adv(cs, 15)
        cs("The block is a theatre: arcade neon, noodle steam, a dryer that sighs. Everyone has a day of their own.")
    with cs.option("*if (prankster >= 55) #Chalk a tiny tag on the Dean's 'University' sign: (it's still the community college)."):
        cs.br("bench", "sign_chalk")
        cs("*set prankster +3")
        cs("*set punch_up_rep +3")
        cs('*set punch_target "dean_sign"')
        cs('*set last_target_tier "up"')
        cs.tr("punch", target="dean_sign", tier="up", clock=V("clock"))
        cs("It is a very small, very true sticker.")
    end_beat(cs, "bench")
    cs("*finish")


def beat_drift(cs, tg, mut, at, loc, prev, **kw):
    """Free-time interlude: Jules wanders somewhere on the block; whoever the schedule puts there is there."""
    name = kw["name"]
    cs(f"*comment {name}: wandering between beats")
    kind = "drift"
    cs("*set clock +10")
    cs("*rand pick 1 6")
    spots = ["cafe", "laundromat", "bench", "landing", "noodle_bar", "arcade"]
    for i, a in enumerate(spots):
        head = f"*if (pick = {i + 1})" if i == 0 else (f"*elseif (pick = {i + 1})" if i < 5 else "*else")
        with cs.block(head):
            cs(f'*set location "{a}"')
    cs("*gosub_scene lib presence")
    cs("[b]${clock_txt} · ${tod} · wandering the block[/b]")
    cs.tr("beat", beat=name, clock=V("clock"), loc=V("location"), mara=V("mara_area"), attendant=V("attendant_area"),
          jogger=V("jogger_area"), neighbor=V("neighbor_area"), lab=V("lab_passed"), tool=V("tool_used"),
          clue=V("clue_found"), athletic=V("athletic"), scripted=V("scripted"))
    chk(cs)
    talk_all(cs)
    if "npc_follows" in mut:
        # BUG on purpose: the neighbor tags along wherever Jules goes (stalker behaviour).
        with cs.block("*if (prankster >= 50)"):
            cs("*set shown_neighbor true")
            cs('Upstairs neighbor (following you around): "Wait up!"')
            cs.tr("talk", npc="neighbor", clock=V("clock"), loc=V("location"), spot="follows", line="Wait up!")
            chk(cs)
    cs("*choice")
    with cs.option("#Nod at whoever's around and keep moving."):
        cs.br(kind, "nod")
        cs("*set clock +3")
    with cs.option("*if (athletic >= 60) #Vault something for no reason."):
        cs.br(kind, "vault")
        cs("*set athletic +2")
        cs("Planter. Bike rack. Mailbox. A new personal best in pointless excellence.")
    with cs.option("*if (prankster >= 65) #Chalk a doodle on the donor banner."):
        cs.br(kind, "banner_doodle")
        cs("*set prankster +2")
        cs("*set punch_up_rep +2")
        cs('*set punch_target "donor_banner"')
        cs('*set last_target_tier "up"')
        cs.tr("punch", target="donor_banner", tier="up", clock=V("clock"))
        cs("A small robot with a graduation cap now haunts the banner.")
    with cs.option("*if (bus_here) #Glance at the bus idling at the curb."):
        cs.br(kind, "glance_bus")
        cs("It rumbles, glowing like a sleepy aquarium on wheels.")
    adv(cs, 2)
    end_beat(cs, name)
    cs("*finish")


def beat_last_bus(cs, tg, mut, at, loc, prev, backend, **kw):
    bus = W.bus()
    last, depart = bus["last"], bus["depart"]
    clue = backend["clue"]
    ping = (int(clue["time"][:2]) * 60 + int(clue["time"][3:])) if clue else 1421
    begin(cs, "last_bus", at, loc, prev, "The Cafe Row last-bus stop: the sign says " + W.hhmm(depart) + ". The dean says the bus runs empty.")
    cs("*label stop_menu")
    cs("*gosub_scene lib presence")
    cs("It is ${clock_txt}.")
    with cs.block("*if (bus_here)"):
        cs.br("last_bus", "bus_at_curb")
        cs("A bus idles at the curb, windows glowing like a sleepy aquarium.")
    with cs.block("*else"):
        cs("No bus right now.")
    talk(cs, "mara")
    talk(cs, "neighbor")
    # the slice: the last bus is at the stop from `last` until `depart`, then gone
    gate = OR("bus_here", f"clock < {depart + 8}") if "bus_after_cutoff" in mut else "(bus_here)"
    cs("*choice")
    with cs.option(f"*if {gate} #Board the bus."):
        cs.br("last_bus", "board")
        cs("*set rode_last_bus true")
        cs("*set boarded_clock clock")
        cs("*set boarded_bus_here bus_here")
        cs.tr("board", clock=V("clock"), bus=V("bus_here"), mara=V("mara_area"))
        chk(cs)
        cs("*set mara_at_board mara_area")
        with cs.block("*if " + AND(OR('mara_area = location', 'mara_area = "on_bus"'), f"clock >= {last}")):
            cs.br("last_bus", "ride_with_mara")
            cs("*set mara_rode true")
            cs.tr("ride", mara=V("mara_area"), clock=V("clock"))
            bond(cs, mut, 3)
            cs("Mara drops onto the seat next to you. 'Count us,' she says. You count one, two, a driver, and a whole lot of people nobody counted.")
        with cs.block("*else"):
            cs.br("last_bus", "ride_alone")
            cs("You ride the last bus with a few strangers and your own thoughts. The bus is not empty.")
        cs.tr("end", how="bus", clock=V("clock"), lab=V("lab_passed"), clue=V("clue_found"), first_fall=V("first_fall"),
              rep=V("punch_up_rep"), bond=V("mara_bond"))
        chk(cs)
        cs("*ending")
    with cs.option("*if " + AND("clue_available", "tool_used", "not(witness_ping)", f"clock >= {ping - 16}", f"clock < {last}") + f" #Wait for the {W.hhmm(ping)} ping on your phone."):
        cs.br("last_bus", "watch_ping")
        with cs.block(f"*if (clock < {ping})"):
            cs(f"*set clock {ping}")
        cs("*gosub_scene lib presence")
        cs("*set witness_ping true")
        cs("Your phone buzzes: registrar.harbor.campus, sync-ping, FreeCafeWifi_TotallyLegit. Right on time. Right on the wrong network.")
        cs("*goto stop_menu")
    with cs.option("*if " + AND(f"clock < {last}", "clock >= 1380") + " #Wait for the last bus to pull in (" + W.hhmm(last) + ")."):
        cs.br("last_bus", "wait_for_last_bus")
        cs(f"*set clock {last}")
        cs("*gosub_scene lib presence")
        cs("Headlights swing across the neon. Right on time, which the dean will not enjoy hearing.")
        cs("*goto stop_menu")
    with cs.option("*if " + AND("next_bus > clock", "next_bus <= (clock + 45)") + " #Wait for the next bus."):
        cs.br("last_bus", "wait_next_bus")
        cs("*set clock next_bus")
        cs("*gosub_scene lib presence")
        cs("You watch the street until headlights show up.")
        cs("*goto stop_menu")
    with cs.option("*if (clock < 1439) #Wait five minutes."):
        cs.br("last_bus", "wait")
        adv(cs, 5)
        cs("*goto stop_menu")
    with cs.option("#Walk home."):
        cs.br("last_bus", "walk_home")
        cs("You walk back under the neon. The last bus rumbles off or doesn't; either way, you have a story and a stack of evidence.")
        cs.tr("end", how="walk", clock=V("clock"), lab=V("lab_passed"), clue=V("clue_found"), first_fall=V("first_fall"),
              rep=V("punch_up_rep"), bond=V("mara_bond"))
        chk(cs)
        cs("*ending")
    cs("*ending")


BEATS = {
    "opening": beat_opening, "moving_day": beat_moving_day, "first_fall": beat_first_fall,
    "cafe_shift": beat_cafe_shift, "bag_steps": beat_bag_steps, "pc_lab": beat_pc_lab,
    "transit": beat_transit, "laundromat": beat_laundromat, "bench": beat_bench, "drift": beat_drift,
    "last_bus": beat_last_bus,
}
BEAT_PLACE = {  # where Jules is during each beat
    "moving_day": "landing", "first_fall": "landing", "cafe_shift": "cafe", "bag_steps": "cafe",
    "pc_lab": "apartment", "transit": "apartment", "laundromat": "laundromat", "bench": "bench",
    "last_bus": "bus_stop", "drift": "bench",
}
BEAT_ALL = ["moving_day", "first_fall", "cafe_shift", "bag_steps", "pc_lab", "transit", "laundromat", "bench"]


# ------------------------------------------------------------------------------------------------
# story spine: which beats, in which order, at which times. Tags weight the choices.
# ------------------------------------------------------------------------------------------------
def build_spine(seed: int, tg: dict) -> list:
    r = T.rng_for(seed, "spine")
    start = tg["start_clock"]
    w = {  # weights (0 = never)
        "moving_day": 100 if tg["day1"] else 0,
        "first_fall": 20 + tg["athletic"],
        "cafe_shift": 60,
        "bag_steps": 25 + tg["prankster"] // 2 + (20 if tg["reputation"] == "punch_up" else 0),
        "pc_lab": 30 + tg["studious"] // 2,
        "transit": 40 if (tg["lab_passed"] or tg["rushes_tool"]) else 20,
        "laundromat": 30,
        "bench": 35,
    }
    chosen = []
    if tg["day1"]:
        chosen.append("moving_day")
    pool = [b for b in BEAT_ALL if b not in chosen and w[b] > 0]
    want = r.randint(4, 6)
    while len(chosen) < want and pool:
        pick = r.choices(pool, weights=[w[b] for b in pool])[0]
        pool.remove(pick)
        chosen.append(pick)
    if "transit" in chosen and "pc_lab" not in chosen and not tg["lab_passed"] and not tg["rushes_tool"]:
        chosen.append("pc_lab")  # the usual order; rushes_tool is what skips it
    # proposed times
    windows = {
        "moving_day": (960, 1060), "cafe_shift": (400, 1380), "bag_steps": (1050, 1075),
        "pc_lab": (480, 1400), "transit": (480, 1400), "laundromat": (420, 1260), "bench": (480, 1300),
    }
    times = {}

    def rint(lo, hi):
        return r.randint(min(lo, hi), max(lo, hi))

    def pick_when(lo, hi, npc_key, area):
        """Sometimes pick a time when the NPC is NOT where this beat expects them (tests the 'absent' branches)."""
        floor = max(start + 10, lo)
        mins = list(range(floor, max(floor, hi) + 1))
        away = [m for m in range(max(start + 10, 0), 1400) if W.npc(npc_key).area_at(m) != area]
        here = [m for m in mins if W.npc(npc_key).area_at(m) == area]
        if away and (r.random() < 0.3 or not here):
            return r.choice(away)
        return r.choice(here or mins)

    for b in chosen:
        if b == "first_fall":
            # neighbor is at the landing 16:00-19:00, 21:30-24:00 (read from the schedule below)
            ok = [m for m in range(max(start + 10, 900), 1400) if W.npc("neighbor").area_at(m) == "landing"]
            ok = ok or [max(start + 10, 1000)]
            away = [m for m in range(max(start + 10, 900), 1400) if W.npc("neighbor").area_at(m) != "landing"]
            times[b] = r.choice(away) if (away and r.random() < 0.25) else r.choice(ok)
        elif b == "cafe_shift":
            times[b] = pick_when(400, 1380, "mara", "cafe")
        elif b == "laundromat":
            times[b] = pick_when(420, 1260, "attendant", "laundromat")
        elif b == "bag_steps" and r.random() < 0.6:
            steps = [m for m in range(max(start + 10, 900), 1400) if W.npc("mara").entry_at(m).spot == "cafe_steps"]
            times[b] = r.choice(steps) if steps else r.randint(1050, 1075)  # Mara's break on the cafe steps
        elif b == "bag_steps":
            times[b] = rint(max(start + 10, 480), 1300)
        else:
            lo, hi = windows[b]
            times[b] = rint(max(start + 10, lo), max(max(start + 10, lo), hi))
    if "transit" in chosen and "pc_lab" in chosen and not tg["rushes_tool"] and times["transit"] < times["pc_lab"]:
        times["transit"], times["pc_lab"] = times["pc_lab"], times["transit"]
    order = sorted(chosen, key=lambda b: (times[b], b))
    last_at = max(r.randint(1330, 1438), (times[order[-1]] + 12) if order else 0)
    spine = []
    prev = tg["location"]
    spine.append(("opening", start, tg["location"], {}))
    n_drift = 0
    cur = start
    for b in order:
        if r.random() < 0.7 or not n_drift:
            n_drift += 1
            spine.append((f"drift_{n_drift:02d}", cur + 10, "bench", {"kind": "drift"}))
        spine.append((b, min(times[b], 1430), BEAT_PLACE[b], {}))
        cur = times[b]
    spine.append(("last_bus", min(last_at, 1438), "bus_stop", {}))
    return spine


# ------------------------------------------------------------------------------------------------
def backend_facts(tg: dict) -> dict:
    """Facts from the real backend: the lab's answers, the tool name, and what the transit logs really contain."""
    transit, lab = W.backend()
    rows = lab.load_rows()
    truth = lab.truth(rows)
    texts = transit.generate_logs(tg["log_seed"])
    if not tg["registrar_pings"]:
        texts = {p: "\n".join(l for l in t.splitlines() if " EVT " not in l) + "\n" for p, t in texts.items()}
    p = transit.parse(texts)
    clue = transit.find_clue(p)
    busiest = max(p["avg_by_stop"], key=p["avg_by_stop"].get)
    last_rows = [int(m.group(1)) * 60 + int(m.group(2)) for t in texts.values()
                 for m in __import__("re").finditer(r"T(\d\d):(\d\d) BUS=LAST", t)]
    return {
        "lab": {"dean_avg": truth["dean_avg"], "faulty_rows": truth["faulty_rows"], "busiest": truth["busiest_stop"],
                "tool": lab.TOOL, "score": 1.0},
        "clue": clue, "nights": len(p["nights"]), "busiest": busiest, "busiest_avg": p["avg_by_stop"][busiest],
        "dropouts": len(p["dropouts"]), "latest_bus_row_minute": max(last_rows) if last_rows else None,
    }


def generate(seed: int, tag_items=None, out: Path | None = None, trace: bool = False, mutate=(), soft: bool = False) -> dict:
    given = T.parse_tags(tag_items) if not isinstance(tag_items, dict) else tag_items
    mut = set(mutate or [])
    for m in mut:
        if m not in MUTATIONS:
            raise ValueError(f"unknown mutation {m!r}; known: {', '.join(MUTATIONS)}")
    tg, notes = T.fill_tags(seed, given)
    backend = backend_facts(tg)
    spine = build_spine(seed, tg)
    registry: list = []
    files = {"lib": build_lib(trace, mut, soft)}
    for name, at, loc, kw in spine:
        cs = CS(trace, registry)
        kind = "drift" if name.startswith("drift_") else name
        fn = BEATS[kind]
        prev = "bench"
        fn(cs, tg, mut, at=at, loc=loc, prev=prev, backend=backend, name=name)
        files[name] = cs.text()
    files["startup"] = build_startup(seed, tg, spine, backend, trace, mut)
    manifest = {
        "seed": seed, "tags": tg, "notes": notes, "mutation": sorted(mut), "trace": trace, "soft": soft,
        "spine": [{"scene": n, "at": a, "at_hhmm": W.hhmm(a), "where": l} for n, a, l, _ in spine],
        "branches": sorted(set(registry)), "backend": backend,
    }
    if out:
        out = Path(out)
        (out / "scenes").mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            (out / "scenes" / f"{name}.txt").write_text(text)
        scenes = [n for n, *_ in spine]
        (out / "mygame.js").write_text('nav = new SceneNavigator(["startup",\n' + ",\n".join(f'  "{s}"' for s in scenes) + "\n]);\nstats = {};\n")
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True, default=str) + "\n")
    manifest["files"] = files
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", action="append", default=[], help="name=value (see README for the tag list)")
    ap.add_argument("--trace", action="store_true", help="add [[T ...]] marker lines the tester reads")
    ap.add_argument("--playable", action="store_true", help="also copy the ChoiceScript web page so you can open the story in a browser (put --out under vendor/choicescript/web/)")
    ap.add_argument("--mutate", action="append", default=[], choices=sorted(MUTATIONS))
    a = ap.parse_args(argv)
    m = generate(a.seed, a.tag, Path(a.out), a.trace, a.mutate)
    if a.playable:
        src = T.__file__ and Path(__file__).resolve().parent.parent / "vendor" / "choicescript" / "web" / "mygame"
        for f in ("index.html", "credits.html"):
            if (src / f).exists():
                (Path(a.out) / f).write_text((src / f).read_text())
        print(f"playable: serve vendor/choicescript with `python3 -m http.server 8123 -d vendor/choicescript`, "
              f"then open http://localhost:8123/web/{Path(a.out).name}/index.html")
    print(f"seed {a.seed}: {len(m['spine'])} scenes, tags={json.dumps(m['tags'], sort_keys=True)}")
    for n in m["notes"]:
        print("  note:", n)


if __name__ == "__main__":
    main()
