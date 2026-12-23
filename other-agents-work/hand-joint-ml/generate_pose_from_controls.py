#!/usr/bin/env python3
"""Turn a few controls into a natural full finger pose, and (optionally) into Jules/Mara bone rotations.

Examples:
  python generate_pose_from_controls.py --named typing
  python generate_pose_from_controls.py --curl 0.6 0.6 0.7 0.6 --like relaxed
  python generate_pose_from_controls.py --curl 1 1 1 1 --like fist --rig jules

--curl gives the four per-finger curl controls (index middle ring pinky, 0 = straight, 1 = fully curled).
--like copies spread and thumb controls from a named learned pose (relaxed, typing, phone, open_palm, fist, wave).
--rig runs Blender to map the anatomical angles onto that character's rig and writes bone rotations JSON.
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand_pose_model import HandPoseModel, FG

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--named")
    ap.add_argument("--curl", nargs=4, type=float)
    ap.add_argument("--like", default="relaxed")
    ap.add_argument("--spread", nargs=4, type=float)
    ap.add_argument("--dip", choices=["coupled", "video"], default="coupled")
    ap.add_argument("--rig", choices=["jules", "mara"])
    ap.add_argument("--out")
    a = ap.parse_args()
    m = HandPoseModel()
    if a.named:
        ctrl = m.named_controls(a.named)
    else:
        ctrl = m.named_controls(a.like)
        if a.curl:
            for f, c in zip(FG, a.curl):
                ctrl[f + "_curl"] = c
        if a.spread:
            for f, s in zip(FG, a.spread):
                ctrl[f + "_spread"] = s
    pose = m.decode(ctrl, dip=a.dip)
    res = {"controls": ctrl, "dip_mode": a.dip, "anatomical_angles_deg": {k: round(v, 2) for k, v in pose.items()}}
    if a.rig:
        tmp = os.path.join(HERE, "generated", f"angles_{a.rig}.json")
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        json.dump(pose, open(tmp, "w"))
        out = a.out or os.path.join(HERE, "generated", f"pose_{a.rig}.json")
        subprocess.run(["/workspace/gamedev/bin/blender", "-b", "--python", os.path.join(HERE, "angles_to_rig.py"), "--", a.rig, tmp, out],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        res["bone_rotations_file"] = out
        res["bones"] = json.load(open(out))["bones"]
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
