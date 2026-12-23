import re
s=open('solve5.py').read()
s=s.replace('''    def signed(self, Q):
        d, CP, fi, reg = self.mesh.closest(Q)
        w = winding_batch(Q, self.VW, self.TW)
        sg = np.where(np.abs(w) > 0.5, -1.0, 1.0)''','''    def signed(self, Q, band=0.02):
        # winding only for points within 'band' of the surface (farther points are outside)
        d, CP, fi, reg = self.mesh.closest(Q)
        sg = np.ones(len(Q))
        near = np.where(d < band)[0]
        if len(near):
            w = winding_batch(Q[near], self.VW, self.TW)
            sg[near] = np.where(np.abs(w) > 0.5, -1.0, 1.0)''')
open('solve5.py','w').write(s)
