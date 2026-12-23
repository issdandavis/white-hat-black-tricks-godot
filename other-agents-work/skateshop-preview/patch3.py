
p='/workspace/skateshop-preview/preview.gd'; s=open(p).read()
a='''	lights.reparent(nl); porch.reparent(nl)'''
assert a in s
s=s.replace(a,'''	porch.reparent(nl)''')
open(p,'w').write(s)
