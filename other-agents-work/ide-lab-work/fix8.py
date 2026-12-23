p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
out=[]
i=0
BS=chr(92)
fixed=[]
while i < len(L):
    l=L[i]
    # a string literal broken across lines by a real newline: join with next line and replace newline by \n
    if l.count('"') % 2 == 1 and i+1 < len(L) and L[i+1].startswith('"'):
        joined = l + BS + 'n' + L[i+1]
        # could be more
        i += 1
        while joined.count('"') % 2 == 1 and i+1 < len(L):
            i += 1
            joined += BS + 'n' + L[i]
        out.append(joined); fixed.append(joined.strip()[:80]); i += 1; continue
    out.append(l); i += 1
open(p,'w').write('\n'.join(out))
print(fixed)
