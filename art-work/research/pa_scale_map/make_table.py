import math, pa_layout as L
def g(v, key):
    for lm in v["landmarks"]:
        if lm["real"] == key: return lm
rows = ["| Real place (reference) | Real distance from downtown | Variant A game spot (x, z) | A distance | A squeeze | A zone | Variant B game spot | B distance | B zone |", "|---|---|---|---|---|---|---|---|---|"]
for k, r in L.REAL.items():
    if k == "downtown": continue
    d = math.hypot(*r["xz"])
    cells = [r["name"], f"{d/1000:.2f} km"]
    for v in (L.A, L.B):
        lm = g(v, k)
        if lm is None or lm["xz"] is None:
            cells += (["—", "—", "—", lm["zone"] if lm else "cut"] if v is L.A else ["—", "—", lm["zone"] if lm else "cut"]); continue
        gd = math.hypot(lm["xz"][0]-60, lm["xz"][1]-112)
        if v is L.A: cells += [f"{lm['name']} ({lm['xz'][0]}, {lm['xz'][1]})", f"{gd:.0f} m", f"1 : {d/max(gd,1):.1f}", lm["zone"]]
        else: cells += [f"({lm['xz'][0]}, {lm['xz'][1]})", f"{gd:.0f} m", lm["zone"]]
    rows.append("| " + " | ".join(cells) + " |")
open("landmark_table.md", "w").write("\n".join(rows) + "\n"); print("\n".join(rows))
