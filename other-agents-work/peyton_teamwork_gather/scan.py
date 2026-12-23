import os, hashlib, collections, json
REPO='/workspace/college-hacker-game'
SKIP_TOP={'math98-venv','ui-venv','voice-venv','gamedev','scbe','scbe-ro','scbe-ref','scbe-kaggle-scan','va_rfi','room-reference-photos','essay','essay3','essay_zip','engl101','algebra','hw','school','writings','clay_ideas','qcc','trading-bot','patent','college-hacker-game','site','site_ad','site_fix'}
def h(p):
    m=hashlib.sha1()
    with open(p,'rb') as f:
        while b:=f.read(1<<20): m.update(b)
    return m.hexdigest()
repo=collections.defaultdict(list)
for root,dirs,files in os.walk(REPO):
    if root==REPO: dirs=[d for d in dirs if d!='.git']
    for fn in files:
        p=os.path.join(root,fn)
        if os.path.islink(p): continue
        try: repo[h(p)].append(os.path.relpath(p,REPO))
        except Exception as e: pass
json.dump(repo,open('repo_hashes.json','w'))
out={}
for top in sorted(os.listdir('/workspace')):
    tp=os.path.join('/workspace',top)
    if top in SKIP_TOP or not os.path.isdir(tp): continue
    c=collections.Counter(); sz=collections.Counter(); new=[]
    for root,dirs,files in os.walk(tp):
        dirs[:]=[d for d in dirs if d not in ('.git','.godot','node_modules','__pycache__')]
        for fn in files:
            p=os.path.join(root,fn)
            if os.path.islink(p): c['link']+=1; continue
            try:
                s=os.path.getsize(p); hh=h(p)
            except Exception: continue
            if hh in repo: c['dup']+=1; sz['dup']+=s
            else: c['new']+=1; sz['new']+=s; new.append((os.path.relpath(p,'/workspace'),s))
    out[top]={'counts':dict(c),'sizes':dict(sz),'new':new}
    print(f"{top:28s} dup={c['dup']:6d} new={c['new']:6d} newMB={sz['new']/1e6:9.1f}")
json.dump(out,open('outside_scan.json','w'))
