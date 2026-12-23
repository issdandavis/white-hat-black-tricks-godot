import os,re,collections
texts={}
for root,ds,fs in os.walk('.'):
    ds[:]=[d for d in ds if d!='.godot']
    for f in fs:
        if f.endswith(('.gd','.tscn','.tres','.gdshader','.gdshaderinc','.json','.godot','.cfg','.py')):
            texts[os.path.join(root,f)[2:]]=open(os.path.join(root,f),errors='ignore').read()
blob='\n'.join(texts.values())
assets=[]
for root,ds,fs in os.walk('assets'):
    for f in fs:
        if f.endswith('.import') or f.endswith('.uid'): continue
        assets.append(os.path.join(root,f))
un=[]
for a in assets:
    b=os.path.basename(a)
    if b in blob or a in blob: continue
    un.append(a)
print('assets',len(assets),'not mentioned by filename',len(un), round(sum(os.path.getsize(a) for a in un)/1e6,1),'MB')
for a in sorted(un): print('  ',round(os.path.getsize(a)/1e3),'KB',a)
