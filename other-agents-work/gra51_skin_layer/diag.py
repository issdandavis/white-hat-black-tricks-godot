import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
who, cloth, pose = sys.argv[1], sys.argv[2], sys.argv[3]
W = who.capitalize()
D = np.load(f'data/{who}.npz')
V = D[f'{W}_Body|{pose}']; T = D[f'{W}_Body|tris']
inv, VW, TW = weld(V, T)
print(who, 'body verts', len(V), 'welded', len(VW), 'tris', len(TW))
E = adjacency(len(VW), TW)
g = coo_matrix((np.ones(len(E)), (E[:,0], E[:,1])), shape=(len(VW), len(VW)))
n, lab = connected_components(g, directed=False)
print('components', n)
for c in range(n):
    P = VW[lab==c]; print(' comp', c, len(P), P.min(0).round(3), P.max(0).round(3))
Ea = np.sort(np.vstack([TW[:,[0,1]], TW[:,[1,2]], TW[:,[2,0]]]), axis=1)
u, cnt = np.unique(Ea, axis=0, return_counts=True)
print('boundary edges', (cnt==1).sum(), 'nonmanifold', (cnt>2).sum())
N = vertex_normals(VW, TW)
H = D[f'{cloth}|{pose}']
invc, CW, CT = weld(H, D[f'{cloth}|tris'])
Ec = adjacency(len(CW), CT)
gc = coo_matrix((np.ones(len(Ec)), (Ec[:,0], Ec[:,1])), shape=(len(CW), len(CW)))
nc, labc = connected_components(gc, directed=False)
print(cloth, 'welded', len(CW), 'components', nc, np.bincount(labc))
for c in range(nc):
    P = CW[labc==c]; print('  ccomp', c, len(P), P.min(0).round(3), P.max(0).round(3))
tree = cKDTree(VW)
d, j = tree.query(H)
s = np.einsum('ij,ij->i', H - VW[j], N[j])
print(cloth, 'signed pct', np.percentile(s*1000, [1,5,25,50,75,95]).round(1))
