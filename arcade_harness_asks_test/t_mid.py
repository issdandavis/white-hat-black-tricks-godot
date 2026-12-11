import sys, os, json, hashlib, shutil
sys.path.insert(0, "/workspace/college-hacker-game/arcade_lab/tools")
from arcade_client import launch, Bridge
port=int(sys.argv[1]); rendered = sys.argv[2]=="rendered"; out=os.path.dirname(os.path.abspath(__file__))
p=launch("lab", port, rendered=rendered, log=os.path.join(out,"mid_%s_%d.log"%(sys.argv[2],port)))
def h(f): return hashlib.sha256(open(f,"rb").read()).hexdigest()[:12]
def oracle(sim):
    # simple: parry pulse just before strike, dodge ring just before strike, attack when staggered
    inp={}
    tts=float(sim.get("time_to_strike",-1))
    if sim.get("phase")=="tell" and 0 <= tts <= 0.1:
        if sim.get("kind")=="ring": inp["dodge"]=True
        else: inp["parry"]=True
    if float(sim.get("stun_left",0))>0.05: inp["attack"]=True
    return inp
try:
    b=Bridge(port)
    moments={}
    # find moment ticks
    b.call("arcade_start", cabinet="parry_pulse", seed=7)
    t=0
    for i in range(5000):
        o=b.call("observe")["obs"]["arcade"]; sim=o.get("sim",{})
        r=b.call("arcade_step", inputs=oracle(sim), frames=1)
        ev=[e.get("type") for e in r["result"].get("events",[])]
        t+=1
        if "tell" not in moments and sim.get("phase")=="tell" and 0.3<float(sim.get("tell_progress",0))<0.8: moments["tell"]=t-1
        if "parry" not in moments and ("parry" in ev or "perfect" in ev): moments["parry"]=t
        if "hit" not in moments and "hit" in ev: moments["hit"]=t
        if r["result"].get("done"): break
    print("moments(ticks)", moments)
    for name,tick in sorted(moments.items()):
        b.call("arcade_start", cabinet="parry_pulse", seed=7)
        t=0
        while t<tick:
            o=b.call("observe")["obs"]["arcade"]; sim=o.get("sim",{})
            b.call("arcade_step", inputs=oracle(sim), frames=1); t+=1
        hs=set(); row=[]
        for label,kw in [("on",{}),("off",{"juice":False}),("varB",{"variant":"no_juice"}),("on2",{"juice":True})]:
            r=b.call("observe", screenshot=True, **kw)
            hs.add(r["obs"]["arcade"]["state_hash"])
            src=r["obs"].get("screenshot_path","")
            if src:
                dst=os.path.join(out,"%s_%s.png"%(name,label)); shutil.copyfile(src,dst); row.append((label,h(dst)))
            else: row.append((label,"no-shot"))
        print(name, "tick", tick, "state_hash_same", len(hs)==1, row)
finally:
    try: b.call("quit")
    except Exception: pass
    if p.poll() is None: os.killpg(p.pid,15)
