p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
k=[i for i,l in enumerate(L) if '"(?m)^([A-Z_]+) = " + tq3)' in l][0]
L[k] = L[k].replace('+ tq3)', "+ \"(\" + tq3 + \"|''')\")")
open(p,'w').write('\n'.join(L))
print(L[k])
