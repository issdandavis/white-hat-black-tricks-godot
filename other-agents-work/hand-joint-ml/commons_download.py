import sys, json, urllib.parse, urllib.request, time, os
UA={'User-Agent':'hand-joint-ml-research/1.0 (internal art research; low volume)'}
def api(**p):
    p.setdefault('format','json'); p.setdefault('action','query')
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
        except Exception as e: time.sleep(3)
    return {}
titles=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out={}
if os.path.exists('videos/commons_meta.json'): out=json.load(open('videos/commons_meta.json'))
for i in range(0,len(titles),10):
    d=api(titles='|'.join(titles[i:i+10]), prop='imageinfo', iiprop='url|size|mime|extmetadata', iiextmetadatafilter='LicenseShortName|Artist|LicenseUrl|Credit')
    for pg in d.get('query',{}).get('pages',{}).values():
        ii=(pg.get('imageinfo') or [{}])[0]; em=ii.get('extmetadata',{})
        import re
        art=re.sub('<[^>]+>','',em.get('Artist',{}).get('value','')).strip()
        out[pg['title']]=dict(url=ii.get('url'), page=ii.get('descriptionurl'), w=ii.get('width'), h=ii.get('height'), dur=ii.get('duration'), size=ii.get('size'), license=em.get('LicenseShortName',{}).get('value'), license_url=em.get('LicenseUrl',{}).get('value'), artist=art)
    time.sleep(1)
json.dump(out, open('videos/commons_meta.json','w'), indent=1, ensure_ascii=False)
for t,m in out.items():
    print(m['license'],'|',m['w'],'x',m['h'],'|',round((m['dur'] or 0)),'s |',round((m['size'] or 0)/1e6,1),'MB |',t)
    if not m['url']: continue
    fn='videos/'+urllib.parse.unquote(m['url'].rsplit('/',1)[1]).replace(' ','_')
    m['file']=fn
    if os.path.exists(fn) and os.path.getsize(fn)==m['size']: continue
    if (m['size'] or 0) > 400e6: print('  skip big'); continue
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(m['url'],headers=UA),timeout=300) as r, open(fn,'wb') as f:
                while True:
                    b=r.read(1<<20)
                    if not b: break
                    f.write(b)
            break
        except Exception as e:
            print('  err',e); time.sleep(5)
json.dump(out, open('videos/commons_meta.json','w'), indent=1, ensure_ascii=False)
