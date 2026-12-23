import numpy as np, sys
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load('data/snapcopy_v16_final.npz'); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
L = SkinLayer(V, T)
SP = Samples(C, TC, 6)
P = SP.points(C); P0 = SP.points(C0)
s, CP, fi, N, dd = L.signed(P, method='rim')
s0 = L.signed(P0, method='rim')[0]
j = np.argmin(s)
print('deepest sample', j, 'tri', SP.ti[j], 'pos', P[j].round(4), 's %.2f orig %.2f' % (s[j]*1000, s0[j]*1000))
ex = CP[j]-P[j]; ex /= np.linalg.norm(ex); print('exit', ex.round(3), 'closest pt', CP[j].round(4))
tri = TC[SP.ti[j]]; print('tri verts', tri, 'edges mm', [round(np.linalg.norm(C[tri[a]]-C[tri[(a+1)%3]])*1000,1) for a in range(3)])
print('tri vert signed mm', np.round(L.signed(C[tri], method='rim')[0]*1000, 2), 'orig', np.round(L.signed(C0[tri], method='rim')[0]*1000, 2))
near = np.where((np.linalg.norm(P - P[j], axis=1) < 0.010) & (s < -0.006))[0]
near = near[np.argsort(s[near])]
print('samples within 10 mm deeper than 6 mm:', len(near))
for k in near[:14]:
    e = CP[k]-P[k]; e /= np.linalg.norm(e)
    print('  tri %5d s %6.2f orig %6.2f pos %s dist %.1f exit %s angle_to_deepest_exit %.0f deg' % (SP.ti[k], s[k]*1000, s0[k]*1000, P[k].round(3), np.linalg.norm(P[k]-P[j])*1000, e.round(2), np.degrees(np.arccos(np.clip(e@ex, -1, 1)))))
# shell: is the deepest sample on inner or outer surface? compare with paired vertex
