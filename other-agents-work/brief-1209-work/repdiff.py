import json,sys,os,threading
sys.path.insert(0,'/workspace/college-hacker-game/godot_slice/tools/agent_client')
from bridge_client import Bridge, launch
acts=json.load(open(sys.argv[1])); N=int(sys.argv[2])
res={}
def run(port):
    p=launch(port=port,fast=True,log='/workspace/brief-1209-work/rd_%d.jsonl'%port,stdout_path='/workspace/brief-1209-work/rd_%d.log'%port)
    b=Bridge(port); obs=[]
    for a in acts[:N+1]:
        a=dict(a); n=a.pop('action')
        if n=='reset': a['seed']=1
        r=b.call(n,**a); obs.append((n,r.get('obs_hash'),r.get('obs')))
    res[port]=obs; b.call('quit'); p.wait(30)
ts=[threading.Thread(target=run,args=(p,)) for p in (18790,18791)]
[t.start() for t in ts]; [t.join() for t in ts]
def diff(a,b,path=''):
    out=[]
    if isinstance(a,dict) and isinstance(b,dict):
        for k in sorted(set(a)|set(b)): out+=diff(a.get(k),b.get(k),path+'.'+str(k))
    elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)): out+=diff(x,y,path+'[%d]'%i)
    elif a!=b: out.append((path,str(a)[:150],str(b)[:150]))
    return out
A,B=res[18790],res[18791]
for i,(x,y) in enumerate(zip(A,B)):
    if x[1]!=y[1]:
        print('step',i,x[0]); [print(d) for d in diff(x[2],y[2])[:12]]; break
else: print('no diff')
