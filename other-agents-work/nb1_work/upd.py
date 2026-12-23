import sys, json, os, re, datetime
D='/workspace/college-hacker-game/docs/'
st_path='/workspace/nb1_work/state.json'
st=json.load(open(st_path)) if os.path.exists(st_path) else {'files':[], 'questions':[]}
def run(newfiles, questions, qhead, notes=None):
    for n in (notes or []):
        if n not in st.setdefault('notes',[]): st['notes'].append(n)
    # newfiles: list of (fname, scene, summary, board_short)
    idx=D+'writing/00_INDEX.md'
    t=open(idx).read().split('\n')
    # insert rows after last row starting with "| `" before "## Source files"
    end=[i for i,l in enumerate(t) if l.startswith('## Source files')][0]
    last=max(i for i in range(end) if t[i].startswith('| `'))
    rows=[f"| `{f}` | {s} | {sm} |" for f,s,sm,b in newfiles if not any(f in l for l in t)]
    t[last+1:last+1]=rows
    txt='\n'.join(t).rstrip('\n')+'\n'
    if questions:
        txt+=f"\n## {qhead}\n\n"+'\n'.join(questions)+'\n'
    open(idx,'w').write(txt)
    for f,s,sm,b in newfiles:
        if not any(x[0]==f for x in st['files']): st['files'].append([f,b])
    json.dump(st,open(st_path,'w'))
    # board: re-read live
    bp=D+'TEAM_BOARD.md'
    lines=open(bp).read().split('\n')
    i=[k for k,l in enumerate(lines) if l.startswith('| New Bot 1 |')][0]
    cells=lines[i].split(' | ')
    c=cells[3]
    c=re.sub(r'^(Dec 5, [^:]*PT: .*?\. Before that, d|D)one \(Dec 5, about 1:50 AM PT\):', 'Done (Dec 5, about 1:50 AM PT):', c, flags=re.S) if False else c
    now=datetime.datetime.now().strftime('%-I:%M %p')
    m=re.search(r'[Dd]one \(Dec 5, about 1:50 AM PT\):',c)
    tail='D'+c[m.start()+1:]
    new='**Dec 5, about '+now+' PT (t208u):** '+'; '.join(f"`{f}` {b}" for f,b in st['files'])+('; '+'; '.join(st.get('notes',[])) if st.get('notes') else '')+'. Before that: '+tail.replace('Done (Dec 5','done (Dec 5',1)
    cells[3]=new
    lines[i]=' | '.join(cells)
    open(bp,'w').write('\n'.join(lines))
