import sys, json, urllib.parse, urllib.request, time
UA={'User-Agent':'hand-joint-ml-research/1.0 (internal art research)'}
def api(**p):
    p.setdefault('format','json'); p.setdefault('action','query')
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except Exception as e:
            time.sleep(3)
    return {}
seen={}
for q in sys.argv[1:]:
    d=api(list='search', srnamespace=6, srlimit=40, srsearch=q+' filetype:video')
    res=d.get('query',{}).get('search',[])
    print('=== ',q,len(res))
    for x in res:
        print('  ',x['title']); seen[x['title']]=1
    time.sleep(1)
titles=list(seen)
for i in range(0,len(titles),20):
    d=api(titles='|'.join(titles[i:i+20]), prop='imageinfo', iiprop='url|size|mime|extmetadata', iiextmetadatafilter='LicenseShortName|Artist|LicenseUrl')
    for pg in d.get('query',{}).get('pages',{}).values():
        ii=(pg.get('imageinfo') or [{}])[0]
        em=ii.get('extmetadata',{})
        lic=em.get('LicenseShortName',{}).get('value')
        print(lic,'|',ii.get('width'),'x',ii.get('height'),'|',ii.get('duration'),'s |',round(ii.get('size',0)/1e6,1),'MB |',pg['title'])
