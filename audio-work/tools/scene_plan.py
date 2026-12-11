"""Plan ElevenLabs packs for the scenes: per speaker (greedy across scenes, <=12 lines / <=1400 chars), lines separated by ' [long pause]'.
Writes voice/scenes/_packs.json and voice/scenes/_packs/sp_NN.txt (the exact prompt text). Safe to re-run only BEFORE generation (ids are stable by order)."""
import os, re, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from scene_specs import SCENES
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(A, "voice", "scenes"); os.makedirs(os.path.join(D, "_packs"), exist_ok=True)
V = {}
for p in json.load(open(os.path.join(A, "voice", "elevenlabs", "_packs.json"))): V[p["speaker"]] = (p["voice"], p["voice_id"])
def plain(t): return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", t)).strip()
lines = []   # (scene, idx, speaker, tagged)
for sid, s in SCENES.items():
    n = 0
    for r in s["rows"]:
        if r["t"] == "L": n += 1; lines.append((sid, n, r["spk"], r["text"]))
def build():
    packs, cur = [], {}
    for sid, n, spk, txt in lines:
        c = cur.get(spk)
        if c and (len(c["ids"]) >= 12 or c["chars"] + len(txt) + 14 > 1400):
            packs.append(c); c = None
        if not c: c = cur[spk] = dict(speaker=spk, voice=V[spk][0], voice_id=V[spk][1], ids=[], plain=[], tagged=[], chars=0)
        c["ids"].append("%s_%02d" % (sid, n)); c["plain"].append(plain(txt)); c["tagged"].append(txt); c["chars"] += len(txt) + 14
    packs += list(cur.values())
    # stable order: by first appearance
    first = {}
    for i, (sid, n, spk, txt) in enumerate(lines): first.setdefault("%s_%02d" % (sid, n), i)
    packs.sort(key=lambda p: first[p["ids"][0]])
    for i, p in enumerate(packs, 1):
        p["pack"] = "sp_%02d" % i
        p["prompt"] = " [long pause]\n\n".join(p["tagged"])
        p["chars"] = len(p["prompt"])
        open(os.path.join(D, "_packs", p["pack"] + ".txt"), "w", encoding="utf-8").write(p["prompt"])
    json.dump(packs, open(os.path.join(D, "_packs.json"), "w"), indent=1)
    return packs
if __name__ == "__main__":
    P = build(); print(len(P), "packs", sum(p["chars"] for p in P), "chars")
    for p in P: print(p["pack"], p["speaker"], p["voice"], len(p["ids"]), p["chars"])
