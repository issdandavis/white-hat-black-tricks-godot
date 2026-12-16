"""Parse OSM tiles -> compact local-metre reference (design study only; ODbL; not shipped)."""
import glob,json,math,xml.etree.ElementTree as ET
LAT0,LON0=48.1190,-123.4300  # origin ~ First St & Lincoln St (downtown)
def xy(lat,lon):
    x=(lon-LON0)*111320*math.cos(math.radians(LAT0)); z=-(lat-LAT0)*110574  # +x east, +z south
    return round(x,1),round(z,1)
nodes={}; ways={}; poi=[]
for f in sorted(glob.glob("tiles/*.osm")):
    r=ET.parse(f).getroot()
    for n in r.iter("node"):
        nodes[n.get("id")]=(float(n.get("lat")),float(n.get("lon")))
        tg={t.get("k"):t.get("v") for t in n.findall("tag")}
        if tg.get("amenity")=="ferry_terminal" or tg.get("man_made") in("tower","lighthouse"):
            poi.append((tg,n.get("lat"),n.get("lon")))
    for w in r.iter("way"):
        tg={t.get("k"):t.get("v") for t in w.findall("tag")}
        ways[w.get("id")]=(tg,[nd.get("ref") for nd in w.findall("nd")])
cls={"coast":[], "major":[], "minor":[], "path":[], "stream":[], "industrial":[], "park":[], "building":[], "wood":[]}
names={}
for wid,(tg,refs) in ways.items():
    pts=[xy(*nodes[r]) for r in refs if r in nodes]
    if len(pts)<2: continue
    h=tg.get("highway")
    if tg.get("natural")=="coastline": cls["coast"].append(pts)
    elif h in("primary","trunk","secondary","tertiary","primary_link","secondary_link"): cls["major"].append(pts)
    elif h in("residential","unclassified","living_street"): cls["minor"].append(pts)
    elif h in("cycleway","footway","path","steps","track") and tg.get("footway") not in ("sidewalk","crossing"): cls["path"].append(pts)
    elif tg.get("waterway") in("stream","river"): cls["stream"].append(pts)
    elif tg.get("landuse") in("industrial","port") or tg.get("industrial"): cls["industrial"].append(pts)
    elif tg.get("leisure") in("park","nature_reserve","pitch") : cls["park"].append(pts)
    elif tg.get("natural")=="wood" or tg.get("landuse")=="forest": cls["wood"].append(pts)
    elif "building" in tg: cls["building"].append(pts)
    nm=tg.get("name")
    if nm and (h or tg.get("waterway")):
        names.setdefault(nm,[]).extend(pts[::max(1,len(pts)//4)])
json.dump({"origin_latlon":[LAT0,LON0],"axes":"+x east,+z south, metres","classes":cls,"poi":[(p[0].get("name"),xy(float(p[1]),float(p[2])),p[0]) for p in poi]},open("pa_ref_local.json","w"))
for k,v in cls.items(): print(k,len(v))
for p in poi: print(p[0].get("name"),p[0].get("amenity") or p[0].get("man_made"),xy(float(p[1]),float(p[2])))
# street centroids for grid
for s in ["North Laurel Street","North Oak Street","North Lincoln Street","North Chase Street","North Peabody Street","North Valley Street","North Cherry Street","East Front Street","East First Street","West First Street","West Front Street","East 2nd Street","East 3rd Street","East 4th Street","East 8th Street","East Lauridsen Boulevard","West Lauridsen Boulevard","Hurricane Ridge Road","Ediz Hook Road","Marine Drive","Race Street","North Race Street","South Race Street","Peabody Creek","Valley Creek","Ennis Creek","Tumwater Creek","Dry Creek","White Creek","Lees Creek"]:
    if s in names:
        p=names[s]; xs=[a for a,b in p]; zs=[b for a,b in p]
        print(f"{s:28s} x[{min(xs):7.0f},{max(xs):7.0f}] z[{min(zs):7.0f},{max(zs):7.0f}] mean x {sum(xs)/len(xs):7.0f} z {sum(zs)/len(zs):7.0f}")
    else: print(s,"--")
print([n for n in names if "Creek" in n])
