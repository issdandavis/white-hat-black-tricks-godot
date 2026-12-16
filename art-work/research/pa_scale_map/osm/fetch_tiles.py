"""OSM API 0.6 /map tiles for a wide Port Angeles reference (design study only, NOT shipped). (c) OSM contributors, ODbL."""
import os,time,subprocess
W,S,E,N=-123.525,48.085,-123.385,48.150
nx,ny=4,4
dx=(E-W)/nx; dy=(N-S)/ny
for i in range(nx):
  for j in range(ny):
    w=W+i*dx; s=S+j*dy; out=f"tiles/t_{i}_{j}.osm"
    if os.path.exists(out) and os.path.getsize(out)>5000: continue
    url=f"https://api.openstreetmap.org/api/0.6/map?bbox={w:.5f},{s:.5f},{w+dx:.5f},{s+dy:.5f}"
    r=subprocess.run(["curl","-sS","-m","150","-A","graphy2-design-study/1.0","-o",out,"-w","%{http_code} %{size_download}",url],capture_output=True,text=True)
    print(i,j,r.stdout,r.stderr.strip(),flush=True); time.sleep(1.5)
