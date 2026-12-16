"""Issaquah, WA topography + land-cover study for White Hat, Black Tricks (Graphy 2, Dec 9 2026).

Inputs (downloaded once into ./data if missing; all free to use):
  * USGS 3DEP elevation (public domain, US Government work), ~10.1 m grid, UTM 10N (EPSG:32610),
    via the 3DEPElevation ImageServer exportImage endpoint.
  * USGS/MRLC NLCD 2021 land cover (public domain), same grid, via the MRLC WMS.
  * OpenStreetMap roads, trails, streams (ODbL 1.0: free, but needs the credit line
    "(c) OpenStreetMap contributors"; we only use it for analysis and design reference).
Outputs (in this folder): issaquah_topo_map.png, issaquah_profiles.png, issaquah_stats.json,
  issaquah_heightmap_10m.r16 + .json (Terrain3D r16 import test, NOT for shipping as-is).
Run:  python3 topo_analysis.py   (needs numpy, pillow, matplotlib, scipy, tifffile, pyproj)
"""
import json, math, pathlib, urllib.request, urllib.parse
import numpy as np
from PIL import Image
import tifffile
from pyproj import Transformer
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"; DATA.mkdir(exist_ok=True)
X0, Y0, X1, Y1 = 563105.114, 5256626.263, 581413.528, 5274631.223   # UTM 10N extent
W, H = 1810, 1780
PX = (X1 - X0) / W                                                   # ~10.115 m
DEM = DATA / "issaquah_3dep_10m_utm10n.tif"
NLCD = DATA / "nlcd2021_issaquah.png"
OSM = DATA / "osm_issaquah.json"
BBOX_LL = (47.46, -122.16, 47.62, -121.92)

def fetch(url, path, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "WHBT-art-research/1.0"})
    path.write_bytes(urllib.request.urlopen(req, timeout=240).read())

if not DEM.exists():
    fetch("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage?"
          f"bbox={X0},{Y0},{X1},{Y1}&bboxSR=32610&imageSR=32610&size={W},{H}&format=tiff&pixelType=F32"
          "&interpolation=RSP_BilinearInterpolation&f=image", DEM)
if not NLCD.exists():
    fetch("https://www.mrlc.gov/geoserver/mrlc_display/wms?service=WMS&version=1.1.1&request=GetMap"
          f"&layers=NLCD_2021_Land_Cover_L48&styles=&srs=EPSG:32610&bbox={X0},{Y0},{X1},{Y1}"
          f"&width={W}&height={H}&format=image/png", NLCD)
if not OSM.exists():
    s, w, n, e = BBOX_LL
    q = (f'[out:json][timeout:180];(way["highway"~"motorway|trunk|primary|secondary|tertiary|residential|unclassified|path|footway|track|bridleway"]({s},{w},{n},{e});'
         f'way["waterway"~"river|stream"]({s},{w},{n},{e}););out geom tags;')
    fetch("https://maps.mail.ru/osm/tools/overpass/api/interpreter", OSM, urllib.parse.urlencode({"data": q}).encode())

z = tifffile.imread(DEM).astype(np.float64)
gy, gx = np.gradient(z, PX)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))

# ---- NLCD classes by nearest WMS colour ------------------------------------------------------
NL = {11: (71,107,160), 21: (221,201,201), 22: (216,147,130), 23: (237,0,0), 24: (170,0,0), 31: (178,173,163),
      41: (104,170,99), 42: (28,99,48), 43: (181,201,142), 52: (204,186,124), 71: (226,226,193),
      81: (219,216,61), 82: (170,112,40), 90: (186,216,234), 95: (112,163,186)}
rgb = np.asarray(Image.open(NLCD).convert("RGB")).astype(int)
keys = np.array(list(NL)); cols = np.array(list(NL.values()))
d2 = ((rgb[:, :, None, :] - cols[None, None, :, :]) ** 2).sum(-1)
lc = keys[d2.argmin(-1)]
developed = np.isin(lc, [22, 23, 24])          # low/med/high intensity (21 = lawns, parks, road verges)
forest = np.isin(lc, [41, 42, 43])
wetland = np.isin(lc, [90, 95]); water = lc == 11
land = ~water

to_utm = Transformer.from_crs(4326, 32610, always_xy=True)
def rc(lat, lon):
    x, y = to_utm.transform(lon, lat); return int((Y1 - y) / PX), int((x - X0) / PX)

points = {  # (lat, lon) from Wikipedia / map reading; elevation sampled from the DEM
    "Downtown, Front St N & Sunset Way": (47.5301, -122.0326),
    "Gilman Village": (47.5412, -122.0425),
    "Lake Sammamish State Park beach": (47.5573, -122.0647),
    "I-90 / Front St interchange": (47.5440, -122.0350),
}
peaks = {   # highest DEM cell inside a lat/lon box (box chosen by Graphy 2 around each massif)
    "Squak Mountain high point": (47.47, 47.52, -122.07, -122.02),
    "West Tiger high point": (47.47, 47.53, -122.00, -121.95),
    "Cougar Mountain high point (in extent)": (47.49, 47.56, -122.16, -122.08),
}
pt = {}
for name, (la, lo) in points.items():
    r, c = rc(la, lo); pt[name] = round(float(z[r, c]), 1)
for name, (s0, n0, w0, e0) in peaks.items():
    r0, c0 = rc(n0, w0); r1, c1 = rc(s0, e0)
    win = z[r0:r1, c0:c1]; i = np.unravel_index(np.argmax(win), win.shape)
    pt[name] = round(float(win[i]), 1)
    points[name] = (None, None, r0 + i[0], c0 + i[1])

# ---- areas ------------------------------------------------------------------------------------
cell_km2 = PX * PX / 1e6
def pct(m, base=land): return round(100 * (m & base).sum() / base.sum(), 1)
valley = (z < 75) & (slope < 5) & land
dist_forest = ndimage.distance_transform_edt(~forest) * PX
dist_dev = ndimage.distance_transform_edt(~developed) * PX
stats = {
    "extent_km": [round((X1-X0)/1000, 2), round((Y1-Y0)/1000, 2)], "cell_m": round(PX, 3),
    "elev_min_max_m": [round(float(z.min()), 1), round(float(z.max()), 1)],
    "point_elevations_m": pt,
    "landcover_pct_of_land": {"developed_low_med_high": pct(developed), "developed_open_space": pct(lc == 21),
                              "forest": pct(forest), "wetland": pct(wetland),
                              "shrub_grass_pasture": pct(np.isin(lc, [52, 71, 81, 82]))},
    "water_pct_of_extent": round(100 * water.mean(), 1),
    "valley_floor_pct_of_land(<75m & <5deg)": pct(valley),
    "slope_classes_pct_of_land": {k: pct(m) for k, m in {"0-5": slope < 5, "5-15": (slope >= 5) & (slope < 15),
                                  "15-30": (slope >= 15) & (slope < 30), "30+": slope >= 30}.items()},
    "developed_median_elev_m": round(float(np.median(z[developed])), 1),
    "developed_median_slope_deg": round(float(np.median(slope[developed])), 1),
    "forest_median_elev_m": round(float(np.median(z[forest])), 1),
    "forest_median_slope_deg": round(float(np.median(slope[forest])), 1),
    "pct_developed_within_250m_of_forest": round(100 * (dist_forest[developed] <= 250).mean(), 1),
    "median_m_developed_to_forest": round(float(np.median(dist_forest[developed])), 0),
    "pct_forest_within_1km_of_developed": round(100 * (dist_dev[forest] <= 1000).mean(), 1),
}

# ---- OSM lines: grade along trails and roads ---------------------------------------------------
osm = json.load(open(OSM))
def sample_line(geom, step=10.0):
    xy = np.array([to_utm.transform(p["lon"], p["lat"]) for p in geom])
    seg = np.hypot(*np.diff(xy, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 2 * step: return None, None
    s = np.arange(0, L[-1], step)
    x = np.interp(s, L, xy[:, 0]); y = np.interp(s, L, xy[:, 1])
    cc = (x - X0) / PX; rr = (Y1 - y) / PX
    ok = (cc >= 0) & (cc < W - 1) & (rr >= 0) & (rr < H - 1)
    if ok.sum() < 3: return None, None
    hz = ndimage.map_coordinates(z, [rr[ok], cc[ok]], order=1)
    return np.c_[x[ok], y[ok]], hz
def grades(hz, step=10.0, win=3):          # grade over 30 m windows, in %
    h = np.convolve(hz, np.ones(win) / win, mode="valid")
    return np.abs(np.diff(h)) / step * 100
groups = {"trail": [], "local_road": [], "arterial": [], "stream": []}
lines = {k: [] for k in groups}
for e in osm["elements"]:
    t = e.get("tags", {}); g = e.get("geometry")
    if not g: continue
    hw = t.get("highway"); ww = t.get("waterway")
    if hw in ("path", "track", "bridleway") or (hw == "footway" and t.get("footway") not in ("sidewalk", "crossing")):
        k = "trail"
    elif hw in ("residential", "unclassified"): k = "local_road"
    elif hw in ("primary", "secondary", "tertiary", "trunk", "motorway"): k = "arterial"
    elif ww in ("stream", "river"): k = "stream"
    else: continue
    xy, hz = sample_line(g)
    if hz is None: continue
    lines[k].append(xy)
    if len(hz) > 4: groups[k].append(grades(hz))
gstats = {}
for k, arrs in groups.items():
    if not arrs: continue
    a = np.concatenate(arrs)
    gstats[k] = {"sampled_km": round(len(a) * 10 / 1000, 1), "median_grade_pct": round(float(np.median(a)), 1),
                 "p90_grade_pct": round(float(np.percentile(a, 90)), 1),
                 "share_over_10pct": round(100 * float((a > 10).mean()), 1),
                 "share_over_20pct": round(100 * float((a > 20).mean()), 1)}
stats["grade_along_osm_lines"] = gstats
(HERE / "issaquah_stats.json").write_text(json.dumps(stats, indent=2))

# ---- map ----------------------------------------------------------------------------------------
az, alt = math.radians(315), math.radians(45)
aspect = np.arctan2(-gx, gy)
hs = np.sin(alt) * np.cos(np.radians(slope)) + np.cos(alt) * np.sin(np.radians(slope)) * np.cos(az - aspect)
hs = np.clip(hs, 0, 1)
base = np.zeros((H, W, 3))
base[...] = np.array([0.86, 0.84, 0.78])
base[forest] = [0.36, 0.52, 0.34]; base[np.isin(lc, [52, 71, 81, 82, 21])] = [0.74, 0.76, 0.58]
base[developed] = [0.93, 0.62, 0.50]; base[wetland] = [0.45, 0.70, 0.70]; base[water] = [0.42, 0.60, 0.80]
img = base * (0.45 + 0.65 * hs[..., None]); img[water] = [0.42, 0.60, 0.80]
fig, ax = plt.subplots(figsize=(12, 12), dpi=110)
ext = [0, (X1-X0)/1000, 0, (Y1-Y0)/1000]
ax.imshow(np.clip(img, 0, 1), extent=ext)
lev = ax.contour(np.linspace(0, ext[1], W), np.linspace(ext[3], 0, H), z, levels=range(100, 1000, 100), colors="k", linewidths=0.3, alpha=0.45)
def km(xy): return (xy[:, 0] - X0) / 1000, (xy[:, 1] - Y0) / 1000
for xy in lines["stream"]: ax.plot(*km(xy), color="#2f6fb0", lw=0.7)
for xy in lines["arterial"]: ax.plot(*km(xy), color="#444444", lw=1.1)
for xy in lines["trail"]: ax.plot(*km(xy), color="#FFCC40", lw=0.6, alpha=0.9)
for name, v in points.items():
    r, c = (v[2], v[3]) if len(v) == 4 else rc(*v); x, y = c * PX / 1000, (H - r) * PX / 1000
    ax.plot(x, y, "o", ms=4, color="#FF3D6B", mec="k"); ax.text(x + 0.15, y + 0.1, f"{name}\n{pt[name]:.0f} m", fontsize=7)
ax.set_title("Issaquah, WA: USGS 3DEP hillshade (100 m contours) + NLCD 2021 land cover + OSM streams/roads/trails\n"
             "salmon = developed, green = forest, teal = wetland, blue = water, gold = trails, grey = arterials", fontsize=9)
ax.set_xlabel("km east"); ax.set_ylabel("km north")
ax.text(0.2, 0.3, "Data: USGS 3DEP & NLCD 2021 (public domain); streams/roads/trails (c) OpenStreetMap contributors, ODbL", fontsize=6.5, color="k",
        bbox=dict(fc="white", alpha=0.7, lw=0))
fig.savefig(HERE / "issaquah_topo_map.png", bbox_inches="tight"); plt.close(fig)

# ---- profiles -------------------------------------------------------------------------------------
fig, axs = plt.subplots(2, 1, figsize=(11, 6), dpi=110)
for ax, (label, a, b) in zip(axs, [("W-E through downtown (lat 47.530): Cougar Mtn - Issaquah valley floor - Grand Ridge / north foot of Tiger",
                                    (47.530, -122.155), (47.530, -121.925)),
                                   ("N-S (lon -122.035): Sammamish Plateau - valley floor and downtown - Squak Mtn east flank",
                                    (47.615, -122.035), (47.465, -122.035))]):
    r0, c0 = rc(*a); r1, c1 = rc(*b); n = int(math.hypot(r1-r0, c1-c0))
    rr = np.linspace(r0, r1, n); cc = np.linspace(c0, c1, n)
    prof = ndimage.map_coordinates(z, [rr, cc], order=1); dist = np.arange(n) * PX / 1000
    lcp = lc[rr.astype(int), cc.astype(int)]
    ax.fill_between(dist, 0, prof, color="#8a9a7a"); ax.plot(dist, prof, "k", lw=0.8)
    for cls, colr in ((22, "#FF3D6B"), (23, "#FF3D6B"), (24, "#FF3D6B"), (11, "#2f6fb0"), (90, "#45b3b3"), (95, "#45b3b3")):
        m = lcp == cls; ax.scatter(dist[m], prof[m], s=2, color=colr)
    ax.set_title(label + "   (pink = developed, teal = wetland, blue = water)", fontsize=8); ax.set_ylabel("m"); ax.set_xlabel("km")
fig.tight_layout(); fig.savefig(HERE / "issaquah_profiles.png"); plt.close(fig)

# ---- Terrain3D r16 test heightmap (whole extent, normalised 0..1 over [zmin, zmax]) ---------------
zmin, zmax = float(z.min()), float(z.max())
u16 = np.round((z - zmin) / (zmax - zmin) * 65535).astype("<u2")
u16.tofile(HERE / "issaquah_heightmap_10m.r16")
(HERE / "issaquah_heightmap_10m.json").write_text(json.dumps({
    "format": "r16 little-endian, row-major, north-up", "size_px": [W, H], "metres_per_px": round(PX, 3),
    "height_offset_m": round(zmin, 2), "height_scale_m": round(zmax - zmin, 2),
    "terrain3d_import_hint": "Import r16 with r16_size = [W, H], offset = height_offset_m, scale = height_scale_m, "
                             "then vertex_spacing = metres_per_px (or downscale/compress per WORLD_ART_SKATE_TRAILS_DEC9.md sections 4.3-4.6)",
    "source": "USGS 3DEP (public domain)"}, indent=2))
print(json.dumps(stats, indent=2))
