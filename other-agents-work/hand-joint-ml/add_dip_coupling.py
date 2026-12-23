import json
M = json.load(open("/workspace/hand-joint-ml/hand_pose_model.json"))
fits = json.load(open("/workspace/hand-joint-ml/ual/ual_dip_fits.json"))
M["dip_coupling_ual"] = fits
M["dip_coupling_note"] = ("Quadratic DIP = f(PIP) per finger fitted on 1,165 unique hand poses from the CC0 Quaternius "
    "Universal Animation Library 1+2 (hand-keyed finger animation, not video). Used only to correct DIP where MediaPipe "
    "under-reports fingertip bend; see HANDOFF.md.")
json.dump(M, open("/workspace/hand-joint-ml/hand_pose_model.json", "w"), indent=1)
print("ok", {f: [round(x, 4) for x in fits[f]["quad"]] for f in fits})
