import sys, os, json, hashlib, shutil
sys.path.insert(0, "/workspace/college-hacker-game/godot_slice/tools/agent_client")
from bridge_client import launch, Bridge
port=int(sys.argv[1]); out=os.path.dirname(os.path.abspath(__file__))
p=launch(port=port, fast=False, stdout_path=os.path.join(out,"game_%d.log"%port), extra=["--rendering-driver","opengl3"])
def h(f): return hashlib.sha256(open(f,"rb").read()).hexdigest()[:12]
try:
    b=Bridge(port)
    b.call("reset", seed=1, start="day1")
    lst=b.call("arcade_list")["result"]["cabinets"]
    print("GAME arcade_list:", [(c["id"], c.get("mechanic"), "obs_schema" in c) for c in lst])
    b.call("arcade_start", cabinet="parry_pulse", seed=7)
    for i in range(50):
        b.call("arcade_step", inputs={}, frames=1)
    hs=set(); row=[]
    for label,kw in [("on",{}),("off",{"juice":False}),("varB",{"variant":"no_juice"}),("on2",{"juice":True}),("plain",{})]:
        r=b.call("observe", views=["arcade"], **kw)
        hs.add(r["obs"]["arcade"]["state_hash"])
        src=(r["obs"].get("views") or {}).get("arcade")
        if src:
            dst=os.path.join(out,"game_%s.png"%label); shutil.copyfile(src,dst); row.append((label,h(dst)))
        else: row.append((label,str(r["obs"].get("views"))[:120]))
        if kw: row.append(r.get("result"))
    print("GAME views arcade: state_hash_same", len(hs)==1, row)
except Exception as e:
    print("ERR", repr(e))
finally:
    try: b.call("quit")
    except Exception: pass
    if p.poll() is None:
        try: os.killpg(p.pid,15)
        except Exception: p.terminate()
