import os, sys, json
import numpy as np, soundfile as sf
sys.path.insert(0, "/workspace/college-hacker-game/audio-work/tools")
import el_split as E
from synthlib import SR
K = os.path.dirname(os.path.abspath(__file__)) + "/orie_fernhollow"
E.D = K
pk = json.load(open(os.path.join(K, "_packs.json")))[0]
x = E.load(os.path.join(K, "_raw", "XyBDxrmg5xC19hUpB8OH.mp3"))
E.ASR_PACKS = {"kit_01"}
segs, why = E.split_pack(x, pk)
print(len(segs), why)
for rid, (a, b) in segs.items():
    sf.write(os.path.join(K, "_work", rid + ".wav"), x[a:b], SR)
    print(rid, round(a / SR, 2), round(b / SR, 2))
