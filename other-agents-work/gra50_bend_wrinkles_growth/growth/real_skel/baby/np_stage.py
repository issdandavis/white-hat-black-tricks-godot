"""numpy stand-in for the grow_real_skeleton stage transform, for offline prototyping of skull/pose."""
import numpy as np, json, os, types, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.modules.setdefault('bpy', types.ModuleType('bpy'))
mu = types.ModuleType('mathutils'); mu.Vector = None; sys.modules.setdefault('mathutils', mu)
src = open(os.path.join(HERE, '..', 'grow_real_skeleton.py')).read().split("def setup():")[0]
__file__ = os.path.join(HERE, '..', 'grow_real_skeleton.py')
exec(src)
HERE = os.path.dirname(os.path.abspath(__file__)) if os.path.basename(os.path.dirname(os.path.abspath(__file__))) == 'baby' else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'baby')
G = os.path.dirname(HERE)
G = os.path.dirname(HERE)
NAMES = json.load(open(os.path.join(HERE, 'names.json')))
MESH = np.load(os.path.join(HERE, 'bp3d_meshes.npz'))
BASE = {fid + '|' + NAMES[fid]: MESH[fid].astype(float) for fid in MESH.files if fid != 'FJ3201'}

def np_thickness(data, age, region, stature):
    return thickness_factor(data, age, region, stature)

def stage_np(data, age):
    k = sim_at(data, age); stature = float(data['stature_frac'][k]); H = ADULT_H * stature
    zmap = zmap_builder(age, H)
    out = {}
    for name, V0 in BASE.items():
        V = V0.copy()
        tf = thickness_factor(data, age, region_of(name), stature)
        if region_of(name) in SHELL:
            tf = 1.0 - 0.30 * (1.0 - tf)
        c = V.mean(0); X = V - c
        _, _, vt = np.linalg.svd(X, full_matrices=False); ax = vt[0]
        along = np.outer(X @ ax, ax); perp = X - along
        V2 = c + along + perp * tf
        V2[:, 0] *= stature; V2[:, 1] *= stature
        V2[:, 2] = zmap(V2[:, 2])
        out[name] = V2
    return out, stature, H
