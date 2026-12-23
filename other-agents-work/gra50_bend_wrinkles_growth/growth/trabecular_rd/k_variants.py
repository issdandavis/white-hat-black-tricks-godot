# Plate vs rod claim: vary k with the pasted seeding (dt=0.5) and with block seeding (dt=0.5),
# and measure interior bone fraction, mean strut thickness and structure type (plates vs rods via structure model index is overkill;
# use thickness + bone fraction + visual).
import numpy as np, warnings, json
from scipy.ndimage import convolve, distance_transform_edt, label
from probe import run, core, setup
warnings.filterwarnings("ignore")

def stats(V, bm, cs, radius):
    b = V > 0.25; inner = bm & ~cs
    edt = distance_transform_edt(b)
    # strut thickness ~ 2 * mean distance-to-pore at ridge; approximate by 2*mean(edt) over interior bone
    ib = b & core
    thick = float(2 * edt[ib].mean()) if ib.any() else 0.0
    # pores
    pores = ~b & core
    pedt = distance_transform_edt(pores)
    pore = float(2 * pedt[pores].mean()) if pores.any() else 0.0
    zf = [b[z][core[z]].mean() for z in range(3, 77)]
    lab, n = label(b & inner)
    return dict(core_bone=round(float(b[core].mean()), 3), interior_bone=round(float(b[inner].mean()), 3),
                porosity_script=round(float(1 - b[bm].mean()), 3), mean_thickness_vox=round(thick, 2),
                mean_pore_vox=round(pore, 2), z_variation=round(float(np.std(zf)), 3), interior_components=int(n),
                max_V_core=round(float(V[core].max()), 3))

res = {}
for seed in ["pasted", "blocks"]:
    for k in [0.050, 0.055, 0.058, 0.060, 0.062, 0.065]:
        for steps in [2400]:
            U, V, bm, cs, radius = run(steps=steps, dt=0.5, k=k, seed_mode=seed)
            s = stats(V, bm, cs, radius); key = f"{seed}_k{k:.3f}_{steps}"
            res[key] = s; np.savez_compressed(f"kv_{key}.npz", V=V)
            print(key, s, flush=True)
json.dump(res, open("k_variants_results.json", "w"), indent=1)
