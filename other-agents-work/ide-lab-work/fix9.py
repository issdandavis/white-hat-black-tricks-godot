p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
BS=chr(92)
i=[k for k,l in enumerate(L) if l.endswith('var end := src.find("')][0]
assert L[i+1].startswith('class "'), L[i+1]
L[i] = L[i] + BS + 'n' + L[i+1]
del L[i+1]
j=[k for k,l in enumerate(L) if l.startswith('\tvar lines := text.replace(')][0]
L[j] = '\tvar lines := text.replace(String.chr(13), "").split("' + BS + 'n", false)'
open(p,'w').write('\n'.join(L))
print('ok')
