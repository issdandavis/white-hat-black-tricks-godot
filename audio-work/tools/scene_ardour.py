"""Build an Ardour 8 session for each scene from the scene timeline (uses tools/ardour_session.py and the DialogueScene template mixer).
Each dialogue line goes on its character's track at its mix position; per-clip gain_db restores the pack-level dynamics (line files are individually levelled to -18 LUFS)
and trims everything by TRIM dB so the dialogue does not slam the -1 dBTP master limiter. Ambience = the summed bed(s) rendered at the scene's bed level.
No stage pan or reverb send is carried over (add them in Ardour).  Run: /workspace/voice-venv/bin/python tools/scene_ardour.py [scene_id ...] [--export]"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import scene_mix as M
from synthlib import SR, write_ogg
from voice_common import measure_lufs
TRIM = -3.0
CHAR = dict(jules="Jules", mara="Mara", theo="Theo", gus="Gus", tanner="Tanner", pip="Pip", maya="Student Maya", felix="Student Felix", kai="Student Kai", benji="Benji", rafa="Rafa",
            trey="Customer", izack="Izack", omar="Student Omar", dean="Dean", herald="Herald", ottilie="Ottilie")
def build(sid, export):
    R = M.render(sid, light=True); od = os.path.join(M.OUT, sid); N = R["N"]
    bed = np.zeros((N, 2))
    for b in R["S"]["beds"]: bed += M.bed_load(b, N)
    bp = os.path.join(od, sid + "_ambience_bed.ogg"); write_ogg(bp, bed)
    lines = []
    for L in R["lines"]:
        fn = os.path.join(od, "lines", "%02d_%s.ogg" % (L["n"], L["spk"]))
        x, _ = sf.read(fn); lf = measure_lufs(x); lm = measure_lufs(np.stack([L["x"], L["x"]], 1))
        lines.append(dict(file=fn, start=round(L["start"], 3), track=CHAR[L["spk"]], gain_db=round(lm - lf + TRIM, 2)))
    sfx = []
    for s in R["sfx"]:
        src = M.rd(s["path"]); pk = np.abs(src).max() + 1e-9; tgt = 10 ** ((-6.0 + s["gain"]) / 20)
        sfx.append(dict(file=os.path.join(M.A, s["path"]), start=round(s["t"], 3), gain_db=round(20 * np.log10(tgt / pk) + TRIM, 2)))
    J = dict(name=sid, sample_rate=SR, description=R["S"]["title"] + " - built from the scene timeline. Dialogue clips are trimmed %.0f dB. No pan or reverb send carried over." % TRIM,
             tracks={"Ambience": {"gain_db": TRIM}}, ambience=dict(file=bp, start=0.0), lines=lines, sfx=sfx)
    jp = os.path.join(od, sid + "_ardour.json"); json.dump(J, open(jp, "w"), indent=1)
    cmd = [os.path.join(M.A, "tools", "ardour_session.py"), jp, "--out", os.path.join(od, "ardour")]   # NOT scenes/: the tool rmtrees <out>/<name>
    if export: cmd += ["--export", os.path.join(od, sid + "_ardour_mix.wav")]
    r = subprocess.run(cmd, capture_output=True, text=True); print(sid, "rc", r.returncode); print((r.stdout + r.stderr)[-1500:])
    return r.returncode
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; ex = "--export" in sys.argv
    for sid in (a or list(M.SCENES)): build(sid, ex)
