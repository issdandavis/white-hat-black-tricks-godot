#!/usr/bin/env python3
"""One-command verification of tools/embodied_body_godot (MIT License, original).

  python3 tools/embodied_body_godot/verify/run_verify.py [--no-shots] [--no-tests] [--wait-s 600]

1. waits for no other Godot process (one Godot at a time on the shared box); exit 3 if still busy
2. builds the scratch project /workspace/embodied-body-check (never the game) with the addon, runner, demo, tests and
   the in-game IDE addon linked in, and imports it
3. tests.tscn headless -> EMB_RESULT (spec, observation, clamping, joint limits, determinism, reset, fell signal,
   policy parity with Python, trained policies, agent API through IdeApiServer, train server)
4. demo.tscn --shots under xvfb + lavapipe -> verify/shots/<clip>_NNN.png, crawl_sheet.png, roll_sheet.png, crawl.gif
Fails on ERROR / SCRIPT ERROR / Parse Error lines or if godot_slice changed. Writes verify/verify_report.json.
Exit: 0 ok, 1 fail, 3 environment.
"""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
GAME = os.path.dirname(os.path.dirname(TOOL))
SLICE = os.path.join(GAME, "godot_slice")
TRAINER = "/workspace/shared-tools/embodied_trainer"
GH = "/workspace/shared-tools/godot_headless/godot_headless.py"
BAD = re.compile(r"(^|\s)(ERROR|USER ERROR|SCRIPT ERROR):|Parse Error", re.M)
sys.path.insert(0, TRAINER)
import protocol  # noqa: E402


def tree_md5(root):
    h = hashlib.md5()
    for d, dirs, fs in sorted(os.walk(root)):
        dirs.sort()
        for f in sorted(fs):
            if f.endswith((".gd", ".tscn", ".godot", ".tres")):
                p = os.path.join(d, f)
                h.update(p.encode())
                with open(p, "rb") as fh:
                    h.update(hashlib.md5(fh.read()).digest())
    return h.hexdigest()


def marker(text, name):
    for l in text.splitlines():
        if l.startswith(name + " "):
            try:
                return json.loads(l[len(name) + 1:])
            except ValueError:
                return None
    return None


def run_scene(proj, scene, log, args, timeout, render):
    cmd = [sys.executable, GH, "run", "--project", proj, "--scene", scene, "--godot", protocol.GODOT,
           "--timeout", str(timeout), "--log", log, "--json", "--fixed-fps", "60"]
    cmd += (["--rendering-driver", "vulkan", "--lavapipe", "--xvfb", "--window-resolution", "1280x720"] if render
            else ["--headless"])
    cmd += ["--"] + args
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 90)
    text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else r.stdout + r.stderr
    return r.returncode, text, round(time.time() - t, 1)


def sheet(frames, out, title, cols=4, n=8):
    from PIL import Image, ImageDraw
    if not frames:
        return None
    pick = [frames[round(i * (len(frames) - 1) / max(n - 1, 1))] for i in range(min(n, len(frames)))]
    w, h = 480, 270
    rows = (len(pick) + cols - 1) // cols
    im = Image.new("RGB", (cols * w, rows * (h + 24) + 30), (14, 16, 20))
    d = ImageDraw.Draw(im)
    d.text((10, 8), title, fill=(242, 184, 75))
    for i, p in enumerate(pick):
        fr = Image.open(p).convert("RGB").resize((w, h))
        x, y = (i % cols) * w, 30 + (i // cols) * (h + 24)
        im.paste(fr, (x, y + 24))
        k = int(re.search(r"_(\d+)\.png$", p).group(1))
        d.text((x + 8, y + 6), os.path.basename(p) + "  t=%.1fs" % (k * 12 / 60.0), fill=(200, 205, 215))
    im.save(out)
    return out


def gif(frames, out):
    from PIL import Image
    if not frames:
        return None
    ims = [Image.open(p).convert("RGB").resize((640, 360)) for p in frames]
    ims[0].save(out, save_all=True, append_images=ims[1:], duration=200, loop=0, optimize=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--no-tests", action="store_true")
    ap.add_argument("--wait-s", type=float, default=600)
    ap.add_argument("--clips", default=None, help="demo clips; default per engine (Jolt adds still+push and stand+push)")
    ap.add_argument("--engine", default=protocol.ENGINE, help='"Jolt Physics" (default) or "DEFAULT" (GodotPhysics3D)')
    a = ap.parse_args(argv)
    rep = {"started": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "steps": {}}
    before = tree_md5(SLICE) if os.path.isdir(SLICE) else None
    if not protocol.wait_godot_idle(a.wait_s):
        print("Godot busy:", protocol.godot_busy())
        return 3
    P = protocol.write_scratch_project(with_ide=True, engine=a.engine)
    rep["engine"] = a.engine
    out = os.path.join(P, "out")
    r = subprocess.run([protocol.GODOT, "--headless", "--path", P, "--import"], capture_output=True, text=True, timeout=600)
    rep["steps"]["import"] = {"rc": r.returncode}
    ok = True
    if not a.no_tests:
        rc, text, secs = run_scene(P, "res://embodied_tests/tests.tscn", os.path.join(out, "tests.log"),
                                   [], 600, False)
        res = marker(text, "EMB_RESULT") or {}
        bad = [l.strip() for l in text.splitlines() if BAD.search(l)]
        rep["steps"]["tests"] = {"rc": rc, "seconds": secs, "result": res, "error_lines": bad[:20]}
        ok &= bool(res) and res.get("fail_count", 1) == 0 and not bad
        print("tests:", res.get("checks"), "checks,", res.get("fail_count"), "failures", res.get("failures", [])[:10],
              "error lines:", len(bad))
    if not a.no_shots:
        sd = os.path.join(out, "shots")
        clips = a.clips or ("crawl:quadruped,roll:supine" if a.engine == "DEFAULT" else
                            "crawl:quadruped,roll:supine,none:stand:2:12,stand:stand:2:12,walk:stand")
        shutil.rmtree(sd, ignore_errors=True)
        rc, text, secs = run_scene(P, "res://embodied_demo/demo.tscn", os.path.join(out, "shots.log"),
                                   ["--shots=" + sd, "--clips=" + clips, "--seconds=6", "--show-tendons"], 900, True)
        info = marker(text, "EMB_SHOTS") or {}
        dest = os.path.join(HERE, "shots")
        os.makedirs(dest, exist_ok=True)
        for f in glob.glob(os.path.join(dest, "*_???.png")):
            os.unlink(f)
        files = {}
        titles = {"crawl": "crawl policy, 6 s, 1 m floor tiles  forward %.2f m",
                  "roll": "roll policy (supine -> prone), 6 s",
                  "still": "no policy: stand pose held by soft servos + tendon web, 12 N*s shove at t=2 s",
                  "stand": "stand policy, 12 N*s shove at t=2 s",
                  "walk": "walk policy, 6 s, forward %.2f m"}
        made = []
        for clip in info:
            fr = sorted(glob.glob(os.path.join(sd, clip + "_???.png")))
            files[clip] = [shutil.copy(f, dest) for f in fr]
            t = titles.get(clip, clip)
            if "%" in t:
                t = t % info[clip].get("forward_m", 0)
            t += "  (%s; tendon web drawn)" % a.engine if a.engine != "DEFAULT" else ""
            made.append(sheet(files[clip], os.path.join(dest, clip + "_sheet.png"), t))
            if clip in ("crawl", "still", "stand", "walk"):
                made.append(gif(files[clip], os.path.join(dest, clip + ".gif")))
        files["crawl_sheet"] = os.path.join(dest, "crawl_sheet.png") if files.get("crawl") else None
        rep["steps"]["screenshots"] = {"rc": rc, "seconds": secs, "info": {k: {kk: v[kk] for kk in v if kk != "frames"} for k, v in info.items()},
                                       "sheets": [m for m in made if m]}
        ok &= rc == 0 and bool(files["crawl_sheet"])
        print("shots:", rep["steps"]["screenshots"]["sheets"], {k: {kk: v[kk] for kk in v if kk != "frames"} for k, v in info.items()})
    after = tree_md5(SLICE) if os.path.isdir(SLICE) else None
    rep["godot_slice_unchanged"] = before == after
    ok &= before == after
    rep["ok"] = bool(ok)
    with open(os.path.join(HERE, "verify_report.json"), "w") as f:
        json.dump(rep, f, indent=1)
    print("VERIFY", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
