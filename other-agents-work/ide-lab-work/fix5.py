p='ide_lab_catalog.gd'
s=open(p).read()
B=chr(92)
out=[]
i=0
n=0
while i < len(s):
    if s[i]==B and i+1 < len(s) and s[i+1] in 's([' and (i==0 or s[i-1]!=B):
        out.append(B+B+s[i+1]); i+=2; n+=1; continue
    out.append(s[i]); i+=1
open(p,'w').write(''.join(out))
print('fixed', n)
