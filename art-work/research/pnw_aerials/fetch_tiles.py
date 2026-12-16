#!/usr/bin/env python3
"""Fetch 5 km x 5 km NAIP tiles (USGS National Map NAIP ImageServer; public domain) for the PNW east/north transects.
Outputs tiles/<id>.tif (4-band RGBNIR), tiles/<id>.jpg (natural colour, 1800 px = ~2.8 m/px) and tiles/meta.json
Run with a Python that has numpy, tifffile, PIL, e.g. /tmp/r9/venv/bin/python fetch_tiles.py
"""
import json, math, os, sys, time, urllib.request, urllib.parse, io
import numpy as np
from PIL import Image
import tifffile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tiles"); os.makedirs(OUT, exist_ok=True)
SVC = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer"
KM = 5.0; PX = 1800

# id, transect, step label, place, lat, lon
TILES = [
 ("E1","east","Puget lowland valley town","Issaquah, WA",47.5300,-122.0300),
 ("E2","east","Lowland river valley, foothills","Snoqualmie / North Bend, WA",47.5150,-121.8000),
 ("E3","east","Cascade crest, pass","Snoqualmie Pass + Keechelus Lake, WA",47.3900,-121.3700),
 ("E4","east","Alpine Lakes, granite and larch","Enchantment Lakes (Alpine Lakes), WA",47.4700,-120.8100),
 ("E5","east","Rain shadow: dry pine valley","Cle Elum + Teanaway, WA",47.2100,-120.9300),
 ("E6","east","Dry canyon, river, orchards","Wenatchee + Columbia River, WA",47.4200,-120.3200),
 ("E7","east","Scabland plateau, potholes, coulee","Sun Lakes - Dry Falls area, WA",47.5900,-119.3600),
 ("E8","east","Channeled scabland basalt channels","Drumheller Channels, WA",46.9750,-119.1964),
 ("N1","north","River delta, estuary","Snohomish River delta / Everett, WA",47.9800,-122.1700),
 ("N2","north","Delta farmland, tide flats","Skagit Valley / Fir Island, WA",48.3400,-122.4000),
 ("N3","north","Forested coastal ridges + city edge","Chuckanut Mtn / Lake Padden, Bellingham, WA",48.6900,-122.4600),
 ("N4","north","Island, harbour, small fields","San Juan Island / Friday Harbor, WA",48.5400,-123.0100),
 ("N5","north","Foothill river valley, clearcuts","Concrete + Baker River, WA",48.5500,-121.7500),
 ("N6","north","Volcano, glaciers, bare rock","Mount Baker, WA",48.7750,-121.8100),
 ("N7","north","Steep river gorge","Skagit Gorge / Newhalem, WA",48.6900,-121.2000),
 ("N8","north","Glacial-fed reservoirs, steep valley","Diablo Lake + Ross Dam, WA",48.7200,-121.1000),
]

def get(url, tries=4, timeout=120):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            print("  retry", i, e, file=sys.stderr); time.sleep(3*(i+1))
    raise RuntimeError(url)

def bbox(lat, lon):
    dlat = KM*1000/2/110574.0
    dlon = KM*1000/2/(111320.0*math.cos(math.radians(lat)))
    return lon-dlon, lat-dlat, lon+dlon, lat+dlat

meta = {}
for tid, tr, step, place, lat, lon in TILES:
    tif = os.path.join(OUT, tid+".tif"); jpg = os.path.join(OUT, tid+".jpg")
    b = bbox(lat, lon)
    if not os.path.exists(tif):
        q = dict(bbox=",".join(f"{v:.6f}" for v in b), bboxSR=4326, imageSR=4326, size=f"{PX},{PX}", format="tiff", pixelType="U8", interpolation="RSP_BilinearInterpolation", f="image")
        data = get(SVC+"/exportImage?"+urllib.parse.urlencode(q))
        open(tif, "wb").write(data)
    a = tifffile.imread(tif)
    if a.ndim == 3 and a.shape[0] in (3,4) and a.shape[0] < a.shape[-1]: a = np.moveaxis(a, 0, -1)
    rgb = a[..., :3]
    Image.fromarray(rgb).save(jpg, quality=92)
    # footprint year/date
    qq = dict(geometry=f"{lon},{lat}", geometryType="esriGeometryPoint", inSR=4326, spatialRel="esriSpatialRelIntersects", where="Category=1",
              outFields="Name,Year,acquisition_date,resolution_value,vendor", returnGeometry="false", f="json")
    try:
        j = json.loads(get(SVC+"/query?"+urllib.parse.urlencode(qq)))
        feats = [f["attributes"] for f in j.get("features", [])]
    except Exception as e:
        feats = []; print("query fail", e)
    nir = a[..., 3].astype(float) if a.shape[-1] > 3 else None
    r = a[..., 0].astype(float)
    ndvi = ((nir-r)/np.maximum(nir+r, 1)) if nir is not None else None
    m = dict(id=tid, transect=tr, step=step, place=place, lat=lat, lon=lon, bbox_wgs84=[round(v,5) for v in b], km=KM, px=PX,
             footprints=feats, shape=list(a.shape))
    if ndvi is not None:
        m["ndvi_mean"] = round(float(ndvi.mean()),3)
        m["frac_ndvi_gt_0.5"] = round(float((ndvi > 0.5).mean()),3)
        m["frac_ndvi_lt_0.15"] = round(float((ndvi < 0.15).mean()),3)
    m["mean_rgb"] = [int(rgb[..., i].mean()) for i in range(3)]
    meta[tid] = m
    print(tid, place, m.get("ndvi_mean"), [(f.get("Year"), f.get("acquisition_date")) for f in feats][:2])
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
