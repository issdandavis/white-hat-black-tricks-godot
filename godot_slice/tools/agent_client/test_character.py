#!/usr/bin/env python3
"""Character test harness (Dec 9 brief, Part 1b): drive one kit-built NPC through the AgentBridge.

    python3 test_character.py dez [--port 18790] [--headless] [--seed 1]

Launches Godot with --agentic-npcs (+ the bridge), then:
  1. locates the character (char op=locate)
  2. steps game time through its data/npcs/<id>.json timetable and asserts each slot's place is reached
     (and that smart-object spots log a smart use from smart_objects.gd)
  3. stands Jules 3 m away: obs.roster and obs.nearby list it (LOD "rendered");
     moves Jules 220 m away: it drops out of the roster, LOD "data", and its day keeps moving (data-simulated)
  4. talks to it twice: obs.dialogue is a line from its JSON pools, and a voice_hook event fires per line
  5. renders the first, second and third views pointed at it (rendered runs only)
Writes logs/agent_runs/char_<id>.jsonl (every request + reply summary), char_<id>.md and char_<id>_<view>.png.
Exit 0 = all asserts passed. Rendered runs need a display (the script wraps Godot in xvfb-run if there is none).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import GODOT, SLICE, Bridge  # noqa: E402


def hm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


class Run:
    def __init__(self, b, log):
        self.b, self.log, self.checks, self.fail = b, log, [], 0

    def call(self, action, **kw):
        t0 = time.time()
        r = self.b.call(action, **kw)
        obs = r.get("obs") or {}
        row = {"req": dict(kw, action=action), "ok": r.get("ok"), "result": r.get("result"), "error": r.get("error"),
               "wall_ms": int((time.time() - t0) * 1000), "clock": obs.get("clock"),
               "roster": obs.get("roster"), "dialogue": obs.get("dialogue"),
               "events": [e for e in obs.get("events", []) if isinstance(e, list) and e and e[0] in ("voice", "say")],
               "views": obs.get("views")}
        self.log.write(json.dumps(row) + "\n")
        self.log.flush()
        return r

    def check(self, name, cond, detail=""):
        self.checks.append({"check": name, "pass": bool(cond), "detail": detail})
        self.log.write(json.dumps({"check": name, "pass": bool(cond), "detail": detail}) + "\n")
        if not cond:
            self.fail += 1
        print(("PASS " if cond else "FAIL ") + name + ("  -- " + str(detail) if detail else ""), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("char_id")
    ap.add_argument("--port", type=int, default=18790)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--headless", action="store_true", help="no renderer: skip the three views")
    ap.add_argument("--quality", default="medium", help="low|medium|high (low uses less memory on a busy box)")
    ap.add_argument("--resolution", default="1280x720")
    a = ap.parse_args()
    cid = a.char_id
    out_dir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(out_dir, exist_ok=True)
    defn = json.load(open(os.path.join(SLICE, "data", "npcs", cid + ".json")))
    args = [GODOT, "--path", SLICE]
    if a.headless:
        args += ["--headless", "--fixed-fps", "60"]
    else:
        args += ["--rendering-driver", "vulkan", "--fixed-fps", "60", "--resolution", a.resolution]
    args += ["--", "--agent-bridge", "--port", str(a.port), "--agentic-npcs", "--quality=" + a.quality]
    if a.headless:
        args.append("--agent-fast")
    elif not os.environ.get("DISPLAY"):
        args = ["xvfb-run", "-a", "-s", "-screen 0 %sx24" % a.resolution] + args
    env = dict(os.environ)
    if not a.headless and os.path.exists("/usr/share/vulkan/icd.d/lvp_icd.json"):
        env.setdefault("VK_ICD_FILENAMES", "/usr/share/vulkan/icd.d/lvp_icd.json")
    glog = open(os.path.join(out_dir, "char_%s.godot.log" % cid), "w")
    proc = subprocess.Popen(args, stdout=glog, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    log = open(os.path.join(out_dir, "char_%s.jsonl" % cid), "w")
    slots_out, talk_out, views_out = [], [], {}
    try:
        b = Bridge(a.port, connect_timeout=600)
        R = Run(b, log)
        r = R.call("reset", seed=a.seed, start="day1")
        R.check("reset", r.get("ok"), r.get("error"))
        # 1. locate
        r = R.call("char", id=cid, op="locate")
        R.check("located", r.get("ok") and r["result"].get("found"), r.get("error") or r["result"].get("name"))
        R.check("brain-driven (Codet's kit)", r.get("ok") and r["result"].get("driven"), "")
        name = r["result"]["name"] if r.get("ok") else cid
        obs_id = r["result"]["obs_id"] if r.get("ok") else ""
        # 2. timetable: chronological from the first daytime slot; the overnight slot is checked at 23:30
        sched = sorted(defn["schedule"], key=lambda s: hm(s["from"]) if hm(s["from"]) < hm(s["to"]) else 9999)
        wd = (r.get("result") or {}).get("weekday")
        world = json.load(open(os.path.join(SLICE, "data", "npc_worlds", "harbor_end_slice.json")))
        espot = {p["id"]: p.get("engine_spot", p["id"]) for p in world["places"]}

        def eng(pid):
            return espot.get(pid, pid)
        for s in sched:
            if wd and s.get("days") and wd not in s["days"]:
                slots_out.append({"slot": s["id"], "from": s["from"], "to": s["to"], "place": s["place"], "action": s["action"],
                                  "reached_at": "n/a (%s only)" % ",".join(s["days"]), "brain_doing": "", "area": "", "smart_use": None})
                continue
            f, t = hm(s["from"]), hm(s["to"])
            mins = list(range(f + 10, t, 10)) if f < t else list(range(f + 10, 24 * 60, 10))
            hit = None
            last = None
            for m in mins:
                r = R.call("char", id=cid, op="step", minute=m)
                last = r.get("result", {})
                # an authored fixed slot (roster plan) is held by the body; the brain may be elsewhere in its head
                fixed = last.get("fixed_slot") == s.get("id")
                if last.get("spot") == eng(s["place"]) and last.get("arrived") and (fixed or last.get("brain", {}).get("location") == s["place"]):
                    hit = m
                    break
            use = [u for u in (last or {}).get("smart_uses", []) if u["spot"] == s["place"]]
            row = {"slot": s["id"], "from": s["from"], "to": s["to"], "place": s["place"], "action": s["action"],
                   "reached_at": None if hit is None else "%02d:%02d" % (hit // 60, hit % 60),
                   "brain_doing": (last or {}).get("brain", {}).get("doing"), "area": (last or {}).get("area"),
                   "smart_use": use[-1] if use else None, "visible": not (last or {}).get("spot_hidden", True), "hit_min": hit,
                   "fixed": (last or {}).get("fixed_slot") == s.get("id")}
            slots_out.append(row)
            R.check("slot %s reached (%s)" % (s["id"], s["place"]), hit is not None, row["reached_at"] or ("at %s" % (last or {}).get("spot")))
            want_obj = (last or {}).get("spot_object") if hit is not None else None
            if want_obj and hit is not None:
                R.check("smart object used at %s (%s)" % (s["place"], want_obj), bool(use) and use[-1]["object"] == want_obj,
                        use[-1] if use else "no smart use logged")
        # 3. observer near / far, at the first slot they were seen in the open with something to say
        #    (next day: the brain only runs forward in time)
        pools = defn["dialogue"]["lines"]
        # (skip slots at the bakery counter when another slot works: the [E] hunger/bakery need takes focus from talk there)
        def _pick(skip_bakery):
            return next((x for x in slots_out if x.get("hit_min") and x.get("visible") and pools.get(x["action"])
                         and not (skip_bakery and x["place"] == "bakery_counter")), None)
        _cust = {c["id"] for c in defn.get("actions", {}).get("custom", [])}
        pick = next((x for x in slots_out if x.get("hit_min") and x.get("visible") and pools.get(x["action"]) and x["action"] in _cust
                     and x["place"] != "bakery_counter"), None) or _pick(True) or _pick(False) \
            or next((x for x in slots_out if x.get("hit_min") and x.get("visible")), None)
        tmin = pick["hit_min"] + 10 if pick else 9 * 60 + 30
        day0 = int((last or {}).get("day", 1))

        def step_until_visible(day, m0):
            # brains wander off-plan when needs win (a nap, a snack): walk the clock forward until they're in the open
            for k in range(18):
                rr = R.call("char", id=cid, op="step", minute=m0 + 10 * k, day=day)
                x = rr.get("result") or {}
                if x.get("arrived") and not x.get("spot_hidden", True):
                    return m0 + 10 * k
            return m0
        tmin = step_until_visible(day0 + 1, tmin)
        r = R.call("char", id=cid, op="observer", dist=3.0)
        res = r.get("result", {})
        r2 = R.call("observe")
        obs = r2.get("obs", {})
        ros = [x for x in obs.get("roster", []) if x.get("agentic_id") == cid]
        near = [x for x in obs.get("nearby", []) if x.get("id") == obs_id]
        R.check("near: in obs.roster (LOD rendered)", bool(ros) and ros[0]["lod"] == "rendered", ros[0] if ros else obs.get("roster"))
        R.check("near: in obs.nearby with talk verb", bool(near) and "talk" in near[0]["verbs"], near[0]["distance"] if near else "")
        R.check("near: rendered, not far", res.get("lod") == "rendered" and res.get("visible"), res.get("lod"))
        r = R.call("char", id=cid, op="observer", dist=220.0, from_dir=[0, 1])
        res = r.get("result", {})
        r2 = R.call("observe")
        obs = r2.get("obs", {})
        R.check("far: LOD data (not rendered)", res.get("far") and res.get("lod") == "data" and not res.get("visible"), res.get("dist_to_jules"))
        R.check("far: not in obs.roster / nearby", not [x for x in obs.get("roster", []) if x.get("agentic_id") == cid]
                and not [x for x in obs.get("nearby", []) if x.get("id") == obs_id], "")
        p0, s0 = res.get("pos"), res.get("spot")
        cur = res.get("spot")
        nxt = next((x for x in slots_out if x.get("hit_min") and x["hit_min"] > tmin and eng(x["place"]) != cur), None)
        r = R.call("char", id=cid, op="step", minute=nxt["hit_min"] if nxt else min(tmin + 120, 23 * 60 + 50), snap=False, frames=240)
        res = r.get("result", {})
        moved = res.get("pos") != p0 or res.get("spot") != s0
        R.check("far: day keeps moving (data-simulated)", moved and res.get("far"), "%s -> %s, target %s" % (s0, res.get("spot"), res.get("target_spot")))
        # 4. talk (the day after, same time, 1.5 m away)
        step_until_visible(day0 + 2, tmin)
        R.call("char", id=cid, op="observer", dist=1.5)
        all_lines = {ln.replace("{partner}", "Hey") for v in pools.values() for ln in v}
        for k in range(2):
            r = R.call("talk", id=obs_id)
            obs = r.get("obs", {})
            dl = obs.get("dialogue") or {}
            voice = [e[1] for e in obs.get("events", []) if isinstance(e, list) and e and e[0] == "voice"]
            talk_out.append({"ok": r.get("ok"), "speaker": dl.get("speaker"), "line": dl.get("line"), "voice": voice})
            R.check("talk %d ok" % (k + 1), r.get("ok"), r.get("error"))
            R.check("talk %d: line from the JSON pools" % (k + 1), dl.get("line") in all_lines, dl.get("line"))
            R.check("talk %d: voice hook fired for that line" % (k + 1),
                    bool(voice) and voice[-1].get("npc") == cid and voice[-1].get("text") == dl.get("line"), voice[-1] if voice else "none")
            R.call("wait", seconds=3.0)
        if len(talk_out) == 2:
            R.check("talk: lines rotate (or a one-line pool)", talk_out[0]["line"] != talk_out[1]["line"]
                    or sum(1 for v in pools.values() if talk_out[0]["line"] in [x.replace("{partner}", "Hey") for x in v] and len(v) == 1) > 0, "")
        # 5. three views pointed at them
        if a.headless:
            R.check("views (skipped: headless)", True, "")
        else:
            R.call("char", id=cid, op="observer", dist=3.2)
            r = R.call("observe", views=["first", "second", "third"], views_target=cid, view_size=[960, 540])
            vv = (r.get("obs") or {}).get("views") or {}
            for v in ("first", "second", "third"):
                src = vv.get(v)
                ok = bool(src) and os.path.exists(src)
                if ok:
                    dst = os.path.join(out_dir, "char_%s_%s.png" % (cid, v))
                    shutil.copy(src, dst)
                    views_out[v] = dst
                R.check("view %s rendered" % v, ok, src)
        # 6. authored fixed slots (roster plan in data/agentic_cast.json): the shift holds all the way through,
        #    stepping 10 min at a time without snapping (the drift Peyton saw on seed 7 was a nap after lunch)
        cast_all = json.load(open(os.path.join(SLICE, "data", "agentic_cast.json")))
        for sid in cast_all.get(cid, {}).get("fixed_slots", []):
            s = next((x for x in defn["schedule"] if x.get("id") == sid), None)
            if not s:
                R.check("fixed slot %s exists" % sid, False, "not in schedule")
                continue
            f, t = hm(s["from"]), hm(s["to"])
            off = []
            for m in range(f + 20, t, 10):
                r = R.call("char", id=cid, op="step", minute=m, day=day0 + 3, snap=False, frames=2)
                res = r.get("result", {})
                if res.get("target_spot") != eng(s["place"]) or res.get("fixed_slot") != sid:
                    off.append("%02d:%02d %s" % (m // 60, m % 60, res.get("target_spot")))
            R.check("fixed slot %s held %s-%s at %s (authored)" % (sid, s["from"], s["to"], s["place"]), not off, off[:4])
        # 7. unfixed work shifts (custom job actions without an authored fixed slot): the brain alone must hold them
        #    continuously (10 min steps, no snap), so a nap/drift between shifts shows up here (kit sim vs engine can differ)
        fixed_ids = set(cast_all.get(cid, {}).get("fixed_slots", []))
        custom_ids = {c["id"] for c in defn.get("actions", {}).get("custom", [])}
        for s in defn["schedule"]:
            if s.get("id") in fixed_ids or s.get("action") not in custom_ids:
                continue
            f, t = hm(s["from"]), hm(s["to"])
            if f >= t:
                continue
            off = []
            for m in range(f + 20, t, 10):
                r = R.call("char", id=cid, op="step", minute=m, day=day0 + 4, snap=False, frames=2)
                res = r.get("result", {})
                if res.get("target_spot") != eng(s["place"]):
                    off.append("%02d:%02d %s" % (m // 60, m % 60, res.get("target_spot")))
            R.check("shift %s held %s-%s at %s (brain only, no fixed slot)" % (s["id"], s["from"], s["to"], s["place"]), not off, off[:4])
        R.call("quit")
    finally:
        try:
            proc.wait(timeout=60)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
    # summary
    md = ["# Character test: %s (`%s`)" % (defn["identity"]["display_name"], cid), "",
          "%s. Run %s, seed %d, %s." % (defn["identity"]["role"], time.strftime("%Y-%m-%d %H:%M %Z"), a.seed, "headless" if a.headless else "rendered (medium)"), "",
          "**Result: %s** (%d checks, %d failed)" % ("PASS" if R.fail == 0 else "FAIL", len(R.checks), R.fail), "",
          "## Timetable", "", "| slot | window | place | action | reached | brain doing | smart use |", "|---|---|---|---|---|---|---|"]
    for s in slots_out:
        su = s["smart_use"]
        md.append("| %s | %s-%s | %s | %s | %s | %s | %s |" % (s["slot"], s["from"], s["to"], s["place"], s["action"], s["reached_at"] or "NO",
                  s["brain_doing"], "%s -> %s" % (su["object"], su["verb"]) if su else ""))
    md += ["", "## Talk", ""]
    for t in talk_out:
        md.append("- %s: \"%s\" (voice hook: %s)" % (t["speaker"], t["line"], ", ".join("%s %s" % (v.get("key"), v.get("clip")) for v in t["voice"]) or "none"))
    md += ["", "## Views", ""] + ["- %s: `%s`" % (k, v) for k, v in views_out.items()] + ["", "## Checks", ""]
    md += ["- %s %s%s" % ("PASS" if c["pass"] else "**FAIL**", c["check"], (" (%s)" % c["detail"]) if c["detail"] and not c["pass"] else "") for c in R.checks]
    open(os.path.join(out_dir, "char_%s.md" % cid), "w").write("\n".join(md) + "\n")
    print("CHAR_TEST %s %s checks=%d failed=%d" % (cid, "PASS" if R.fail == 0 else "FAIL", len(R.checks), R.fail))
    sys.exit(0 if R.fail == 0 else 1)


if __name__ == "__main__":
    main()
