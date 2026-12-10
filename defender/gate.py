"""Release gate: high-harm recall must not drop, then a precision floor (F2 reported)."""
from __future__ import annotations

from .nlms import predict


def metrics(w, data, threshold=0.0):
    tp = fp = fn = tn = 0
    for x, _cls, y in data:
        pred = predict(w, x) > threshold
        pos = y > 0
        if pred and pos: tp += 1
        elif pred: fp += 1
        elif pos: fn += 1
        else: tn += 1
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f2 = 5 * prec * rec / (4 * prec + rec) if prec + rec else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": round(prec, 6), "recall": round(rec, 6), "f2": round(f2, 6)}


def decide(cand_m, champ_m, precision_floor=0.6):
    """Returns (ship: bool, reason: str). Recall check first: missing a high-harm attack is the costly error."""
    if cand_m["recall"] < champ_m["recall"]:
        return False, "rejected: high-harm recall dropped (%.4f < %.4f)" % (cand_m["recall"], champ_m["recall"])
    if cand_m["precision"] < precision_floor:
        return False, "rejected: precision %.4f below floor %.2f" % (cand_m["precision"], precision_floor)
    return True, "promoted: recall held (%.4f >= %.4f), precision %.4f >= floor, F2 %.4f" % (
        cand_m["recall"], champ_m["recall"], cand_m["precision"], cand_m["f2"])
