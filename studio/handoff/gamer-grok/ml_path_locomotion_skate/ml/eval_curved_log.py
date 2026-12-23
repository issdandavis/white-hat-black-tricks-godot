#!/usr/bin/env python3
"""Evaluate the exported policy on curved cedar-log bank/roller + counter-push taper samples."""
import json, sys
import numpy as np
sys.path.insert(0, "/workspace/ml-locomotion-skate/ml")
import train_path_bender as T

def load(path):
    d = json.load(open(path))
    return d

def fwd(d, X):
    m = np.array(d["input_mean"]); s = np.array(d["input_std"]); sc = np.array(d["output_scale"])
    x = (X - m) / s
    a1 = np.tanh(x @ np.array(d["W1"]) + np.array(d["b1"]))
    a2 = np.tanh(a1 @ np.array(d["W2"]) + np.array(d["b2"]))
    return np.tanh(a2 @ np.array(d["W3"]) + np.array(d["b3"])) * sc

X, Y = T.build_curved_log_samples(6000)
res = {}
for name, path in [("before", sys.argv[1]), ("after", "/workspace/ml-locomotion-skate/ml/ml_path_bend_policy.json")]:
    P = fwd(load(path), X)
    err = np.degrees(np.abs(P - Y))
    res[name] = {
        "pelvis_hip_roll_mae_deg": round(float(err[:, 2].mean()), 3),
        "spine_yaw_mae_deg": round(float(err[:, 3].mean()), 3),
        "spine_lean_mae_deg": round(float(err[:, 4].mean()), 3),
        "knee_ankle_mae_deg": round(float(0.5 * (err[:, 5] + err[:, 6]).mean()), 3),
        "board_carve_mae_deg": round(float(err[:, 9].mean()), 3),
        "all_outputs_norm_rmse": round(float(np.sqrt(np.mean(((P - Y) / np.array(load(path)["output_scale"])) ** 2))), 5),
    }
print(json.dumps(res, indent=1))
json.dump(res, open("/workspace/ml-locomotion-skate/renders/curved_log_policy_eval.json", "w"), indent=1)
