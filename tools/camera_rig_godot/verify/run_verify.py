#!/usr/bin/env python3
"""One-command verification of tools/camera_rig_godot (MIT License, original).

  python3 tools/camera_rig_godot/verify/run_verify.py [--scratch /workspace/camera-rig-check] [--no-shots] [--bindings-only]

1. refuses to run while any Godot process is up (one Godot at a time on the shared box)
2. reads godot_slice's bindings (READ ONLY: scripts/input_config.gd DEFAULTS + main.gd `keys` + raw-key modes) into
   out/game_bindings.json for the conflict check
3. builds a scratch Godot 4.7 project (never the game): res://camera_rig -> addon, res://camera_rig_demo -> demo,
   res://camera_rig_tests -> tests; imports it
4. tests.tscn headless: math vs camera_feel vectors, settings, modes, input conflicts, transitions, collision,
   shoulder, aim/hunt, climb, framing, accessibility, body visibility, look input  -> CAMRIG_RESULT
5. demo.tscn --shots under xvfb + lavapipe: one PNG per mode -> verify/shots/ (+ contact sheet)
Any ERROR / WARNING / SCRIPT ERROR / Parse Error line in a Godot log fails the run. Writes verify/verify_report.json.
Exit: 0 ok, 1 fail, 3 environment (Godot busy / missing).
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
GAME = os.path.dirname(os.path.dirname(TOOL))
SLICE = os.path.join(GAME, "godot_slice")
GODOT = "/workspace/gamedev/bin/godot"
GH = "/workspace/shared-tools/godot_headless/godot_headless.py"
BAD = re.compile(r"(^|\s)(ERROR|WARNING|USER ERROR|USER WARNING|SCRIPT ERROR):|Parse Error", re.M)
SHOTS = ["ots_right", "ots_left", "first_person_body", "climb", "aim_hunt", "dialogue", "sneak_prefect"]


def godot_running():
    r = subprocess.run(["pgrep", "-af", "[Gg]odot"], capture_output=True, text=True)
    busy = []
    for l in r.stdout.splitlines():
        parts = l.split()
        if len(parts) >= 2 and os.path.basename(parts[1]).lower().startswith("godot") and not parts[1].endswith(".py"):
            busy.append(l)
    return busy


def tree_md5(root, exts=(".gd",)):
    h = hashlib.md5()
    for d, _, fs in sorted(os.walk(root)):
        for f in sorted(fs):
            if f.endswith(exts):
                p = os.path.join(d, f)
                h.update(p.encode())
                with open(p, "rb") as fh:
                    h.update(hashlib.md5(fh.read()).digest())
    return h.hexdigest()


def _block(text, start):
    i = text.index(start) + len(start) - 1          # at the opening brace
    depth = 0
    for j in range(i, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
    raise ValueError("unbalanced block after " + start)


def game_bindings(slice_dir=SLICE):
    """godot_slice's composed binding table {action: [spec]} (InputConfig.compose semantics) + raw-key pseudo actions."""
    ic = open(os.path.join(slice_dir, "scripts", "input_config.gd"), encoding="utf-8").read()
    body = _block(ic, "const DEFAULTS := {")
    body = re.sub(r"#[^\n]*", "", body)
    body = re.sub(r",(\s*[}\]])", r"\1", body)
    table = json.loads(body)
    main = open(os.path.join(slice_dir, "scripts", "main.gd"), encoding="utf-8").read()
    keys = _block(main, "var keys := {")
    for action, ks in re.findall(r'"(\w+)":\s*\[([^\]]*)\]', keys):
        names = re.findall(r"KEY_(\w+)", ks)
        specs = [{"key": n.capitalize() if len(n) > 1 else n} for n in names]
        table[action] = specs + [s for s in table.get(action, []) if "key" not in s]
    # raw keys handled outside the InputMap (checked Dec 11): always-on toggles are hard conflicts, mode-only keys are not
    table["raw:build_mode_toggle"] = [{"key": "K"}]
    table["raw:photo_mode_toggle"] = [{"key": "P"}]
    table["raw:build_mode_keys"] = [{"key": k} for k in ["Z", "X", "Tab", "N", "1", "2", "3", "4", "5", "6"]]
    table["raw:photo_mode_keys"] = [{"key": k} for k in ["Escape", "0", "1", "2", "3", "4", "5", "6", "B", "O", "J", "R",
                                                          "N", "Tab", "L", "H", "F12", "Z", "X"]]
    table["raw:rmb_drag_look"] = [{"mouse": 2}]
    return table


def bad_lines(text):
    return [l.strip() for l in text.splitlines() if BAD.search(l)]


def marker(text, name):
    for l in text.splitlines():
        if l.startswith(name + " "):
            try:
                return json.loads(l[len(name) + 1:])
            except ValueError:
                return None
    return None


def run_scene(proj, scene, log, args, timeout, render):
    cmd = [sys.executable, GH, "run", "--project", proj, "--scene", scene, "--godot", GODOT, "--timeout", str(timeout),
           "--log", log, "--json"]
    cmd += (["--rendering-driver", "vulkan", "--lavapipe", "--xvfb", "--window-resolution", "1280x720"] if render
            else ["--headless"])
    cmd += ["--"] + args
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 60)
    text = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else r.stdout + r.stderr
    return r.returncode, text, round(time.time() - t, 1)


def contact_sheet(paths, out):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    ims = [Image.open(p).convert("RGB") for p in paths]
    if not ims:
        return None
    w, h = 640, 360
    cols = 3
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 24))
    for i, (im, p) in enumerate(zip(ims, paths)):
        im = im.resize((w, h))
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default="/workspace/camera-rig-check")
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--bindings-only", action="store_true", help="just write the godot_slice bindings JSON and exit")
    ap.add_argument("--shots-only", action="store_true",
                    help="only (re)take the screenshots and merge them into the existing verify_report.json")
    ap.add_argument("--allow-busy-headless", action="store_true",
                    help="run the light headless import + tests even if other agents' Godot is up (screenshots still wait)")
    o = ap.parse_args(argv)
    P = o.scratch
    out = os.path.join(P, "out")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, ".gdignore"), "w").close()
    slice_before = tree_md5(SLICE) if os.path.isdir(SLICE) else None
    bind_path = os.path.join(out, "game_bindings.json")
    with open(bind_path, "w") as f:
        json.dump(game_bindings(), f, indent=1)
    if o.bindings_only:
        print(bind_path)
        return 0
    rep = {"godot": GODOT, "started": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "steps": {}, "errors": [], "warnings": []}
    busy = godot_running()
    if busy and not o.allow_busy_headless:
        print("refusing to run: a Godot process is already running:\n  " + "\n  ".join(busy))
        return 3
    rep["busy_at_start"] = busy
    if not os.path.exists(GODOT):
        print("no Godot at " + GODOT)
        return 3
    with open(os.path.join(P, "project.godot"), "w") as f:
        f.write('; Scratch project for verifying tools/camera_rig_godot (generated by run_verify.py). Not the game.\n'
                'config_version=5\n\n[application]\nconfig/name="camera-rig-check"\n'
                'run/main_scene="res://camera_rig_demo/demo.tscn"\n'
                'config/features=PackedStringArray("4.7", "Forward Plus")\n\n[display]\n'
                'window/size/viewport_width=1280\nwindow/size/viewport_height=720\n\n'
                '[rendering]\nrendering_device/driver="vulkan"\nanti_aliasing/quality/msaa_3d=2\n')
    links = {"camera_rig": os.path.join(TOOL, "addon", "camera_rig"), "camera_rig_demo": os.path.join(TOOL, "demo"),
             "camera_rig_tests": os.path.join(TOOL, "tests")}
    for n, t in links.items():
        p = os.path.join(P, n)
        if os.path.islink(p):
            os.unlink(p)
        os.symlink(t, p)
    logs = {}
    r = subprocess.run([GODOT, "--headless", "--path", P, "--import"], capture_output=True, text=True, timeout=900)
    logs["import"] = r.stdout + r.stderr
    rep["steps"]["import"] = {"rc": r.returncode}
    vec = "/workspace/shared-tools/camera_feel/vectors.json"
    prev_path = os.path.join(HERE, "verify_report.json")
    if o.shots_only:
        prev = json.load(open(prev_path)) if os.path.exists(prev_path) else {}
        rep["steps"]["tests"] = prev.get("steps", {}).get("tests", {"fail_count": -1, "checks": None})
        rep["steps"]["tests"]["from_previous_run"] = prev.get("finished")
        rep["errors"] = list(prev.get("errors", []))
        rep["warnings"] = list(prev.get("warnings", []))
    rc, text, secs = (0, "", 0.0) if o.shots_only else run_scene(P, "res://camera_rig_tests/tests.tscn", os.path.join(out, "tests.log"),
                               ["--vectors=" + vec, "--bindings=" + bind_path], 150, render=False)
    if not o.shots_only:
        logs["tests"] = text
    res = marker(text, "CAMRIG_RESULT") or {"fail_count": -1}
    if not o.shots_only:
        rep["steps"]["tests"] = {"rc": rc, "seconds": secs, "checks": res.get("checks"), "fail_count": res.get("fail_count"),
                             "failures": res.get("failures"), "groups": res.get("groups")}
    copied = []
    if not o.no_shots:
        busy = godot_running()
        if busy:
            rep["steps"]["screenshots"] = {"skipped": "Godot busy: " + "; ".join(busy)}
        else:
            sd = os.path.join(out, "shots")
            rc, text, secs = run_scene(P, "res://camera_rig_demo/demo.tscn", os.path.join(out, "shots.log"),
                                       ["--shots=" + sd], 600, render=True)
            logs["shots"] = text
            sh = marker(text, "CAMRIG_SHOTS") or {}
            dest = os.path.join(HERE, "shots")
            os.makedirs(dest, exist_ok=True)
            for k in SHOTS:
                if k in sh and os.path.exists(sh[k]["path"]):
                    shutil.copy2(sh[k]["path"], dest)
                    copied.append(os.path.join(dest, os.path.basename(sh[k]["path"])))
            sheet = contact_sheet(copied, os.path.join(dest, "camrig_contact_sheet.png")) if copied else None
            rep["steps"]["screenshots"] = {"rc": rc, "seconds": secs, "files": copied, "contact_sheet": sheet,
                                           "states": {k: v.get("state") for k, v in sh.items()}}
    for tag, text in logs.items():
        for l in bad_lines(text):
            (rep["warnings"] if "WARNING" in l else rep["errors"]).append("%s: %s" % (tag, l))
    rep["slice_unchanged"] = slice_before is None or tree_md5(SLICE) == slice_before
    t = rep["steps"]["tests"]
    rep["ok"] = (not rep["errors"] and not rep["warnings"] and rep["slice_unchanged"] and t["fail_count"] == 0
                 and (o.no_shots or len(copied) == len(SHOTS)))
    rep["finished"] = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    with open(os.path.join(HERE, "verify_report.json"), "w") as f:
        json.dump(rep, f, indent=2)
    print("camera_rig verify: %s | tests %s checks, %s failed | shots %d/%d | errors %d warnings %d | godot_slice unchanged %s"
          % ("OK" if rep["ok"] else "FAIL", t["checks"], t["fail_count"], len(copied), 0 if o.no_shots else len(SHOTS),
             len(rep["errors"]), len(rep["warnings"]), rep["slice_unchanged"]))
    for l in (rep["errors"] + rep["warnings"] + (t.get("failures") or []))[:30]:
        print("  " + l)
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
