"""Paint + Krita stage for every rendered shot that is done and not yet finished. Safe to re-run (resumable).
usage: python3 md_finish.py [--loop] [tags...]"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import md_paint as P, md_krita as K
W_ = "/workspace/cs_moving_day_work"; PS = f"{W_}/passes"
A = "/workspace/college-hacker-game/art-work/cutscenes"
MOOD = {"p1": ("golden", {"gulls": 6}), "p2": ("golden", {"gulls": 4}), "p3a": ("golden", {"mountains": False}), "p3b": ("golden", {"mountains": False}),
        "p4": ("golden", {"gulls": 3}), "p5": ("golden", {}), "p6": ("late_golden", {}), "p6m": ("late_golden", {"mountains": False}), "p6j": ("late_golden", {"mountains": False}),
        "p7": ("evening", {}), "p8": ("evening", {}),
        "lb_bg": ("night", {}), "lb1": ("night", {}), "lb2": ("night", {"accent": 0.0}), "lb3": ("night", {"mountains": False, "key": 0.30, "sat": 0.9, "accent": 0.0}), "lb4": ("night", {"key": 0.4, "accent": 0.0})}
# round 3: the acting beats. Night panels print darker (key = the paint pass exposure target) and with no gold route-accent on the bus.
for t_ in ("p1b", "p3h", "p4r", "p4h", "p5a", "p5b", "p5c"): MOOD[t_] = ("golden", {"gulls": 2} if t_ in ("p1b",) else {"mountains": False} if t_ == "p3h" else {})
for t_ in ("p6a", "p6h", "p6s", "p6r", "p6d", "p6rf"): MOOD[t_] = ("late_golden", {"mountains": False})
for t_ in ("p6sit", "p7a", "p7b"): MOOD[t_] = ("evening", {"mountains": False})
NIGHT_KEY = {"lb_bg": 0.36, "lbm": 0.34, "lbj": 0.3, "lb1": 0.34, "lbh": 0.36, "lbbus": 0.32, "lb2": 0.33, "lbrail": 0.3, "lb2b": 0.32, "lb3": 0.28,
             "lbjq": 0.34, "lb3b": 0.34, "lbaisle": 0.34, "lbclip": 0.3, "lbsit": 0.34, "lbwide": 0.32, "lb4": 0.34, "lb4j": 0.34, "lb4b": 0.34}
for t_, k_ in NIGHT_KEY.items():
    o_ = {"accent": 0.0, "key": k_}
    if t_ in ("lb3", "lbclip", "lbrail", "lb2b", "lbjq", "lb3b") or t_.startswith("lb4") or t_ in ("lbaisle", "lbsit", "lbwide"): o_["mountains"] = False
    if t_ == "lb3": o_["sat"] = 0.9
    MOOD[t_] = ("night", o_)
# round 4: branches, sit action, micro-loop variants (variants reuse the base shot's mood + opts exactly)
for t_ in ("sit_j", "sit_t", "sit_q", "wr_win"): MOOD[t_] = ("evening", {"mountains": False})
for t_ in ("wr_tilt", "wr_pat"): MOOD[t_] = ("late_golden", {"mountains": False})
for t_ in ("p8b", "p8_blink", "p8_breath"): MOOD[t_] = ("evening", {})
MOOD["p1b_strap"] = MOOD["p1b"]
for t_, b_ in (("lb4_blink", "lb4"), ("lb4_breath", "lb4"), ("lb4b_open", "lb4b"), ("lb4b_half", "lb4b")): MOOD[t_] = MOOD[b_]
def dest(tag): return f"{A}/last_bus_stop/krita" if tag.startswith("lb") else f"{A}/moving_day_test/krita"

def finish(tag):
    mood, opts = MOOD[tag]
    P.paint(tag, mood, tag, opts)
    os.makedirs(dest(tag), exist_ok=True)
    K.run(tag, None, f"{dest(tag)}/{tag}.kra")
    open(f"{PS}/{tag}.r3finished", "w").write(time.strftime("%H:%M:%S"))

def pending():
    return [t for t in MOOD if os.path.exists(f"{PS}/{t}.r3done") and not os.path.exists(f"{PS}/{t}.r3finished")]

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        for t in args: finish(t)
    else:
        while True:
            for t in pending():
                try: finish(t); print("FINISHED", t, flush=True)
                except Exception as e: print("FAIL", t, e, flush=True)
            if "--loop" not in sys.argv or "R3_ALL_DONE" in open(f"{W_}/round3.log").read() and not pending(): break
            time.sleep(20)
