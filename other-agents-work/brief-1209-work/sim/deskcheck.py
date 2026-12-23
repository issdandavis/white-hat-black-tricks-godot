import json,sys
L=json.load(open(sys.argv[1])); ev=[e for e in L['events'] if e.get('type')=='act']
def m(t): d,hm=t.split(); h,mi=hm.split(':'); return (int(d[1:])-1)*1440+int(h)*60+int(mi)
off=0; cur=None; i=0
for t in range(13*60+30, 17*60, 10):
    while i<len(ev) and m(ev[i]['t'])<=t: cur=ev[i]; i+=1
    if not cur or cur['place']!='rec_center': off+=10
print(off)
