"""Append the round-3 panel table (number, beat, camera, pan/zoom, hold seconds) + flowchart to each cutscene's NOTES.md, from panels_round3.json."""
import json, sys, re
A = "/workspace/college-hacker-game/art-work/cutscenes"
MARK = "<!-- ROUND3 -->"

FLOW_MD = """### Landing choice flowchart (board locked here; branches NOT painted yet)

Per the brief's §4 (*Detroit* / Mäki on *Max Payne*): lock the lead-in, flowchart the choice, and only paint branch cutscenes once the 25-panel lead-in is approved.

```
[md 01-24 lead-in: arrival -> relic -> bet -> jam -> Theo]
            |
            v
[md 25 landing hold]  lingerable, no auto-advance, breath loop only
            |
   +--------+-------------------------+
   |                                  |
 (1) "Keep wrestling the couch."    (2) "Sit and meet him."
   |                                  |
   v                                  v
 WRESTLE branch (NOT PAINTED)       SIT branch (NOT PAINTED)
 - reuse p6 / p6h / p6s masters     - reuse p8 + p6sit masters
   + cut-ins (hands, can)             + portrait insets for talk
 - 3-5 boards max, then gameplay    - Disco-style: portrait + line,
                                      no new Cafe Row wide
   |                                  |
   +---------------+------------------+
                   v
        [both rejoin: couch upstairs / soda / latte debt]
```

Writing for the branch beats lives in docs/writing/01 (not my lane); when it is approved I board each branch as cut-ins over the existing landing masters first.
"""

FLOW_LB = """### Flow (no choice in this beat)

```
[lb 01-08 stop -> bus -> boarding] -> [lb 09-14 aisle, counter, clipboard] -> [lb 15-19 seat + window, lingerable]
                                                                                      |
                                                                         [E] gets off (game never ends it)
```
Optional later, not boarded: F9, the get-off lines, 04 P2b notebook examine.
"""

def table(js):
    rows = ["| # | Beat (micro-movement) | Camera | Pan / zoom (Godot) | Hold s | Lines | File |", "|---|---|---|---|---:|---|---|"]
    for p in js["panels"]:
        lines = " / ".join(f"{l['speaker']}: \"{l['text']}\" (`{l['id']}`)" for l in p["lines"]) or "(silent)"
        hold = "linger" if p["linger"] else f"{p['hold_s']:.1f}"
        rows.append(f"| {p['n']} | {p['beat']} | {p['camera']} | {p['pan_zoom']} | {hold} | {lines} | `{p['file']}` |")
    return "\n".join(rows)

def run(which):
    d = f"{A}/moving_day_test" if which == "md" else f"{A}/last_bus_stop"
    js = json.load(open(f"{d}/panels_round3.json")); n = len(js["panels"])
    head = f"""
{MARK}
## Round 3 (Dec 5, 2026, PT): acting density pass, {n} panels

Follows `docs/research/storyboard_density_micro_movements.md` (Chief of Staff): §5 panel lists, the micro-movement checklist, and §4's game comparison
(cut-ins/portraits over existing masters for hands, the counter, the clipboard and the offered can; same crop + new face for hideous/perfect;
bodies still while a line is read, micro-loops only on silent holds; punch cut-ins in our own palette, never Persona red/black).
Dialogue is only from docs/writing/01 §A, 02 §F and 04 (eb_g1). Gus stays off-panel. No chibi on the landing hold or the window.

- Panel files: `panels/{which}_r3_NN_<slug>_{{2208x1242,1920x1080,lettered_1920x1080}}.png`. Round-2 panels moved to `panels/round2/`.
- Machine-readable list for the Godot player: `panels_round3.json` (same fields as the table; `hold_s` 0 = lingerable, never auto-advance).
- Hold seconds are silence-plus-read at roughly 15 characters per second with a 1.2 s floor; lines should be in-engine text (VO/localisation).
- Micro-loops (2-3 frame) belong only on silent holds/beat panels: {'md 2, 7, 10, 14, 21, 25' if which == 'md' else 'lb 1, 2, 3, 5, 16, 19'}.
- Krita layered files: `krita/<tag>.kra` (kept out of git by `art-work/cutscenes/.gitignore`).

{table(js)}

{FLOW_MD if which == 'md' else FLOW_LB}
"""
    t = open(f"{d}/NOTES.md").read()
    if MARK in t: t = t[:t.index(MARK)].rstrip() + "\n"
    open(f"{d}/NOTES.md", "w").write(t + head); print("NOTES", which, n)

if __name__ == "__main__":
    for w in (sys.argv[1:] or ["md", "lb"]): run(w)
