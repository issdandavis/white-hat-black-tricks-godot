import sys, os, time, json, hashlib, shutil
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_client import launch, Bridge
port = int(sys.argv[1]); rendered = len(sys.argv) > 2 and sys.argv[2] == "rendered"
log = "/workspace/college-hacker-game/arcade_harness_asks_test/lab_%d.log" % port
p = launch("lab", port, rendered=rendered, log=log)
try:
    b = Bridge(port)
    print("HELLO", json.dumps(b.call("hello").get("result")))
    lst = b.call("arcade_list")["result"]["cabinets"]
    print("LIST mechanic:", [(c["id"], c.get("mechanic"), "obs_schema" in c) for c in lst])
    b.call("arcade_start", cabinet="parry_pulse", seed=7)
    # timing: 2000 steps of 1 frame
    t0 = time.time(); n = 2000
    for i in range(n):
        r = b.call("arcade_step", inputs={}, frames=1)
    dt = time.time() - t0
    print("SPEED %d steps in %.2fs = %.3f ms/step" % (n, dt, dt / n * 1000))
    if rendered:
        out = "/workspace/college-hacker-game/arcade_harness_asks_test"
        h0 = b.call("observe")["obs"]["arcade"].get("state_hash")
        res = {}
        for name, kw in [("juice_on", {}), ("juice_off", {"juice": False}), ("variant_no_juice", {"variant": "no_juice"}),
                         ("juice_on_again", {"juice": True}), ("plain_after", {})]:
            r = b.call("observe", screenshot=True, **kw)
            src = r["obs"]["screenshot_path"]
            dst = os.path.join(out, name + ".png"); shutil.copyfile(src, dst)
            res[name] = (hashlib.sha256(open(dst, "rb").read()).hexdigest()[:12], r.get("result"), r["obs"]["arcade"].get("state_hash"))
        for k, v in res.items(): print("SHOT", k, v)
except Exception as e:
    print("ERR", repr(e))
finally:
    try:
        b.call("quit")
    except Exception: pass
    time.sleep(0.5)
    if p.poll() is None:
        os.killpg(p.pid, 15)
