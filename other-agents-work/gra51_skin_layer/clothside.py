"""GRA-51: classify cloth triangles as outer surface / inner lining / rim (side wall)."""
import numpy as np, sys
sys.path.insert(0,'/workspace/gra51_skin_layer')
from skinclip import weld

def cloth_sides(C, TC, L):
    inv, CW, TW = weld(C, TC)
    s, CP, fi, N, d = L.signed(CW, method='wind')
    fn = np.cross(C[TC[:,1]]-C[TC[:,0]], C[TC[:,2]]-C[TC[:,0]])
    fn /= np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-20)
    cen = C[TC].mean(1)
    sc, CPc, fic, Nc, dc = L.signed(cen, method='wind')
    dot = np.einsum('ij,ij->i', fn, Nc)
    # vertex outwardness (median over tri verts) as tie breaker
    vdot = np.einsum('ij,ij->i', None or N, N)
    side = np.where(dot > 0.35, 1, np.where(dot < -0.35, -1, 0))
    return side, dot, inv, CW
