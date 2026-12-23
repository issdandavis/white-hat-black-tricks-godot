"""slice overlay: original body (orange), dented body (green, from npz V), original cloth (blue), solved cloth (red).
usage: slice_dent.py dented.npz axis val hax vax cx cy cz R out"""
import numpy as np, sys
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
f = sys.argv[1]; axis, val, hax, vax = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
ctr = np.array([float(x) for x in sys.argv[6:9]]); R = float(sys.argv[9]); out = sys.argv[10]
Z = np.load(f); c = 'Jules_Hoodie'
D = np.load('data/jules_anim.npz')
TC = Z[c+'_TC']
def seg_plane(Vv, Tt, axis, val):
    A = Vv[Tt]; d = A[:, :, axis] - val; segs = []
    for tri, dd in zip(A, d):
        pts = []
        for i in range(3):
            j = (i+1) % 3
            if (dd[i] > 0) != (dd[j] > 0):
                t = dd[i]/(dd[i]-dd[j]); pts.append(tri[i] + t*(tri[j]-tri[i]))
        if len(pts) == 2: segs.append(pts)
    return segs
W = 900
im = Image.new('RGB', (W, W), 'white'); dr = ImageDraw.Draw(im)
def mp(p): return ((p[hax]-ctr[hax]+R)/(2*R)*W, W-(p[vax]-ctr[vax]+R)/(2*R)*W)
for g in np.arange(-R, R, 0.01):
    x = (g+R)/(2*R)*W
    dr.line([(x, 0), (x, W)], fill=(235, 235, 235)); dr.line([(0, x), (W, x)], fill=(235, 235, 235))
for (p, q) in seg_plane(Z['V0'], Z['T'], axis, val): dr.line([mp(p), mp(q)], fill='orange', width=2)
for (p, q) in seg_plane(Z['V'], Z['T'], axis, val): dr.line([mp(p), mp(q)], fill=(0, 160, 0), width=2)
Corig = D[c+'|idle'][54].astype(float)
for (p, q) in seg_plane(Corig, TC, axis, val): dr.line([mp(p), mp(q)], fill='blue', width=2)
for (p, q) in seg_plane(Z[c+'_C'], TC, axis, val): dr.line([mp(p), mp(q)], fill='red', width=2)
dr.text((10, 10), 'orange=original hand  green=dented hand  blue=original cloth  red=solved cloth  grid 10mm', fill='black')
im.save(out); print('saved', out)
