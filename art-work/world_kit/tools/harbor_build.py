"""Graphy 2 World Graphics Kit: Harbor End waterfront + ORGANIC road network (Dec 11 2026; ours).
python3 harbor_build.py
Starts from terrain/backup_pre_harbor_dec11/ every run (idempotent), then:
  1. carves the bay (sea y = -3) out of OUR low north valley, raises the playable gravel spit out of the marsh,
     cuts the mill terrace;
  2. lays out roads from the slope/water fields with "how roads work" rules (not traced from any real map):
       R1 shore arterial follows the water at a set distance; R2 tight grid only on flat ground near the water;
       R3 contour streets on slopes; R4 diagonal connectors at a grade cap (switchback naturally);
       R5 stairs where the direct link is too steep for cars; R6 creeks break streets (short span = bridge, else dead end);
       R7 alleys mid-block; R8 sidewalks only on the flat grid and they just end where the street leaves it;
  3. places pier/plaza, ferry dock, marina, the two job lots and shell buildings by terrain + gameplay rules;
  4. flattens the terrain under roads/lots, rewrites r16, masks, features and districts/harbor_layout.json.
Units metres, +X east, +Z south, +Y up. Codet's test box (x 0..120, z 0..80) is kept clear (checked at the end)."""
import json, os, math, heapq, shutil
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(os.path.join(HERE, ".."))
BK = os.path.join(KIT, "terrain", "backup_pre_harbor_dec11")
M = json.load(open(os.path.join(BK, "heightmap_meta.json")))
W, H, SP = M["width"], M["height"], M["spacing_m"]; X0, Z0 = M["min_x"], M["min_z"]
YMIN, YMAX = M["min_elevation_m"], M["max_elevation_m"]
Y0 = YMIN + np.fromfile(os.path.join(BK, "valley_heightmap.r16"), "<u2").reshape(H, W).astype(np.float64) / 65535.0 * (YMAX - YMIN)
FE = json.load(open(os.path.join(BK, "features.json")))
TL = json.load(open(os.path.join(BK, "town_layout.json")))
CAT = {p["id"]: p for p in json.load(open(os.path.join(KIT, "prop_catalog.json")))["props"]}
SEA = -3.0
TEST = (0.0, 120.0, 0.0, 80.0)
xs = X0 + np.arange(W) * SP; zs = Z0 + np.arange(H) * SP; XX, ZZ = np.meshgrid(xs, zs)
def rc(x, z): return int(round((z - Z0) / SP)), int(round((x - X0) / SP))
def samp(A, x, z, order=1):
    return ndi.map_coordinates(A, [np.atleast_1d((np.asarray(z) - Z0) / SP), np.atleast_1d((np.asarray(x) - X0) / SP)], order=order, mode="nearest")
def seg_dist(px, pz, pts):
    d = np.full(np.shape(px), 1e9)
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        vx, vz = bx - ax, bz - az; t = np.clip(((px - ax) * vx + (pz - az) * vz) / (vx * vx + vz * vz), 0, 1)
        d = np.minimum(d, np.hypot(px - (ax + t * vx), pz - (az + t * vz)))
    return d
def smoothstep(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def in_test(x, z, pad=0.0): return TEST[0] - pad <= x <= TEST[1] + pad and TEST[2] - pad <= z <= TEST[3] + pad

# ============ 1. terrain: bay, spit, terrace ============
Y = Y0.copy()
SHORE_Z = -150.0          # downtown waterfront line; west shore bends north toward the terrace
# shoreline wanders (two low sine terms + a bulge where the creek fan pushed sediment out) so nothing downstream is ruler-straight
wob = 9.0 * np.sin(XX / 131.0 + 0.7) + 5.0 * np.sin(XX / 47.0 + 2.1) - 14.0 * np.exp(-((XX - 120.0) / 90.0) ** 2)
sx = np.where(XX < -300, SHORE_Z - ((-300 - XX) / 260.0) ** 2 * 230, SHORE_Z + wob)
SPIT = [(-470.0, -556.0), (-250.0, -606.0), (-20.0, -650.0), (230.0, -690.0)]   # rooted at the west bluff toe
spz = np.interp(XX, [p[0] for p in SPIT], [p[1] for p in SPIT])
bay = (ZZ < sx) & (XX > -700) & (XX < 640) & (Y0 < 22) & ((ZZ > spz) | (XX > SPIT[-1][0]))
edge = np.minimum(sx - ZZ, 22 - Y0); w = np.clip(edge / 40.0, 0, 1)
Y = np.where(bay, np.minimum(Y, Y * (1 - w) + (SEA - 2.5 - 10.0 * w) * w), Y)
strait = (ZZ < spz) & (XX > -250) & (XX < 400) & (Y0 < 45)
Y = np.where(strait, np.minimum(Y, SEA - 8.0 - 0.0), Y)
sd = seg_dist(XX, ZZ, SPIT)
crown = 1.6 - np.clip((sd - 5.0) / 17.0, 0, 1) ** 1.6 * 6.5          # 10 m flat crown for the road, beach slopes to the sea
spit_zone = sd < 26
Y = np.where(spit_zone, np.maximum(Y, crown), Y)
# bluff shelf: where the shore is a bluff, the shore road is cut into its toe on fill (road rule R1c) -> links downtown to the spit root
WEST_SHELF = [(-300.0, -158.0), (-392.0, -184.0), (-446.0, -250.0), (-453.0, -400.0), (-462.0, -515.0), (-470.0, -556.0)]
shd = seg_dist(XX, ZZ, WEST_SHELF)
_cum = np.concatenate([[0], np.cumsum([math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(WEST_SHELF, WEST_SHELF[1:])])])
# target height: 3.6 at downtown end easing to 1.8 at the spit root (projected along the polyline by nearest z)
shy = np.interp(-ZZ, [-p[1] for p in WEST_SHELF], np.linspace(3.6, 1.8, len(WEST_SHELF)))
shw = 1 - smoothstep(9.0, 26.0, shd)
Y = Y * (1 - shw) + shy * shw
# east wharf: the low tidal flats under the east bluff get the working-waterfront fill (industry sits on fill at the flats);
# the rest of the flats stay as mudflats. (Replaces the old carved mill terrace: no cutting bowls into hills.)
TER_C, TER_R, TER_Y = (455.0, -290.0), 60.0, 1.6
WHARF = (408.0, 505.0, -400.0, -172.0)
wx = np.minimum(XX - WHARF[0], WHARF[1] - XX); wz = np.minimum(ZZ - WHARF[2], WHARF[3] - ZZ)
tw = smoothstep(-6.0, 4.0, np.minimum(wx, wz))
td = np.where(tw > 0.01, 0.0, 1e9)
Y = np.where(tw > 0, Y * (1 - tw) + np.maximum(Y, np.interp(ZZ, [-400.0, -230.0, -172.0], [TER_Y, 2.6, 3.8])) * tw, Y)   # fill ramps up to meet downtown
modified = np.abs(Y - Y0) > 0.01
Ys = ndi.gaussian_filter(Y, 1.0); Y = np.where(ndi.binary_dilation(modified, iterations=3), Ys, Y)
# beaches: low land within 16 m of water ramps down to the waterline (gravel); downtown keeps a seawall (handled by builder)
water = Y < SEA
dW = ndi.distance_transform_edt(~water) * SP
beach_cand = (~water) & (dW < 16) & (Y < SEA + 4.5) & ((XX < -260) | spit_zone) & (shd > 11) & (tw < 0.01) & ~((sd < 7) & spit_zone)
Y = np.where(beach_cand, np.minimum(Y, SEA + (Y - SEA) * np.clip(dW / 16.0, 0.15, 1)), Y)
water = Y < SEA; dW = ndi.distance_transform_edt(~water) * SP
inlet = water & (ZZ > SHORE_Z - 12) & (XX > -330)        # tidal creek mouth reaching into town: roads bridge it
dWb = ndi.distance_transform_edt(~(water & ~inlet)) * SP  # distance to open bay water
gz_, gx_ = np.gradient(Y, SP); SLOPE = np.hypot(gx_, gz_)

# ============ 2. roads ============
creeks = [np.array(c["xz"]) for c in FE["creeks"] if len(c["xz"]) > 3]
creek_acc = [np.array(c["acc"]) for c in FE["creeks"] if len(c["xz"]) > 3]
creek_d = np.full(Y.shape, 1e9)
creek_mask = np.zeros(Y.shape, bool)
for c in creeks:
    for x, z in c[::2]:
        r, cc = rc(x, z)
        if 0 <= r < H and 0 <= cc < W: creek_mask[r, cc] = True
creek_d = ndi.distance_transform_edt(~creek_mask) * SP
# existing obstacles: town buildings, Main St, micropath props, district buildings (old), test box
OB = np.zeros(Y.shape, bool)
def rect_mask(cx, cz, hx, hz, rot=0.0, pad=0.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    lx = (XX - cx) * c - (ZZ - cz) * s; lz = (XX - cx) * s + (ZZ - cz) * c
    return (np.abs(lx) <= hx + pad) & (np.abs(lz) <= hz + pad)
for b in TL["buildings"]:
    fp = CAT[b["prop"]].get("footprint_m", [10, 10]); hx, hz = fp[0] / 2, fp[1] / 2
    if abs(b.get("rot_y", 0)) == 90: hx, hz = hz, hx
    OB |= rect_mask(b["xz"][0], b["xz"][1], hx, hz, pad=1.5)
TESTM = (XX >= TEST[0] - 12) & (XX <= TEST[1] + 12) & (ZZ >= TEST[2] - 12) & (ZZ <= TEST[3] + 12)
MAIN = (XX >= -52) & (XX <= 172) & (ZZ >= 100) & (ZZ <= 124)
road_old = [(p[0], p[2]) for p in FE["road"]["points_xyz"]]
def flats_x(z):
    for (x0, z0), (x1, z1) in zip(road_old, road_old[1:]):
        if z0 <= z <= z1: return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return road_old[-1][0]
FLATS = seg_dist(XX, ZZ, road_old) < 6
CAMPUS_GATE = (548.0, 110.0)      # west end of the existing campus banner path

# --- A* on a 4 m grid ---
G = 2   # stride (4 m)
Ig = inlet[::G, ::G]; _ibf = ndi.binary_dilation(inlet, iterations=2); _ii = ndi.distance_transform_edt(_ibf, return_distances=False, return_indices=True); YBR = np.where(_ibf, np.maximum(Y, Y[tuple(_ii)]), Y); Yg = YBR[::G, ::G]; Wg = water[::G, ::G]; Hg, Wd = Yg.shape   # bridge decks over the inlet
def astar(a, b, cost_fn, grade_cap=0.10, hard_cap=0.16, window=None):
    """a, b world (x,z). cost_fn(r,c) -> extra cell cost (inf = blocked). Grade above cap is penalised, above hard_cap blocked."""
    ar, ac = int(round((a[1] - Z0) / (SP * G))), int(round((a[0] - X0) / (SP * G)))
    br, bc = int(round((b[1] - Z0) / (SP * G))), int(round((b[0] - X0) / (SP * G)))
    r0, r1, c0, c1 = 0, Hg - 1, 0, Wd - 1
    if window:
        r0 = max(0, min(ar, br) - window); r1 = min(Hg - 1, max(ar, br) + window); c0 = max(0, min(ac, bc) - window); c1 = min(Wd - 1, max(ac, bc) + window)
    INF = float("inf"); dist = {(ar, ac): 0.0}; prev = {}; pq = [(0.0, 0.0, ar, ac)]
    nb = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1), (-2, -1), (-2, 1), (2, -1), (2, 1), (-1, -2), (1, -2), (-1, 2), (1, 2)]
    step = SP * G
    while pq:
        _f, d, r, c = heapq.heappop(pq)
        if (r, c) == (br, bc): break
        if d > dist.get((r, c), INF): continue
        for dr, dc in nb:
            rr, cc = r + dr, c + dc
            if rr < r0 or rr > r1 or cc < c0 or cc > c1: continue
            ex = cost_fn(rr, cc)
            if ex == INF: continue
            L = math.hypot(dr, dc) * step; gr = abs(Yg[rr, cc] - Yg[r, c]) / L
            if gr > hard_cap: continue
            pen = 1.0 + (0.0 if gr <= grade_cap else 25.0 * (gr - grade_cap) / grade_cap)
            nd = d + L * (pen + ex)
            if nd < dist.get((rr, cc), INF):
                dist[(rr, cc)] = nd; prev[(rr, cc)] = (r, c)
                h = math.hypot(rr - br, cc - bc) * step
                heapq.heappush(pq, (nd + h, nd, rr, cc))
    if (br, bc) not in prev and (br, bc) != (ar, ac): return None
    path = [(br, bc)]
    while path[-1] != (ar, ac): path.append(prev[path[-1]])
    path.reverse()
    return [(X0 + c * SP * G, Z0 + r * SP * G) for r, c in path]
def chaikin(pts, it=3):
    P = np.array(pts, float)
    for _ in range(it):
        if len(P) < 3: break
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]): Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1]); P = np.array(Q)
    return P
def resample(P, step=4.0):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] < step: return P
    s = np.linspace(0, d[-1], int(d[-1] / step) + 1)
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
dWg = dW[::G, ::G]; slg = SLOPE[::G, ::G]; obg = (OB | TESTM | MAIN)[::G, ::G]; crg = creek_d[::G, ::G]; dWbg = dWb[::G, ::G]
roads = []
def add_road(rid, typ, P, width, surface="asphalt", sidewalk=False, rule=""):
    P = resample(chaikin(P, 2) if typ not in ("grid", "alley") else P, 3.0)
    roads.append(dict(id=rid, type=typ, width=width, surface=surface, sidewalk=sidewalk, rule=rule, xz=P))
    return roads[-1]

# R1 shore arterial: keep ~30 m from the water on the flats, never in it; joins the terrace (west) and climbs to the campus gate (east)
def cost_art(r, c):
    if obg[r, c] or dWbg[r, c] < 12: return float("inf")
    if Wg[r, c]: return 6.0 if Ig[r, c] else float("inf")      # short bridge over the inlet beats driving round it
    return 0.06 * (dWbg[r, c] - 24.0) ** 2 / 10.0 + (3.0 if crg[r, c] < 6 else 0.0)
def snap_land(p, need=lambda r, c: True, rad=30):
    """nearest 4 m cell to p that is land, unblocked and passes need()"""
    r0, c0 = int(round((p[1] - Z0) / (SP * G))), int(round((p[0] - X0) / (SP * G))); best = None
    for dr in range(-rad, rad + 1):
        for dc in range(-rad, rad + 1):
            r, c = r0 + dr, c0 + dc
            if 0 <= r < Hg and 0 <= c < Wd and not Wg[r, c] and not obg[r, c] and need(r, c):
                d = dr * dr + dc * dc
                if best is None or d < best[0]: best = (d, r, c)
    return (X0 + best[2] * SP * G, Z0 + best[1] * SP * G)
# west end: where the downtown flats meet the bluff shelf; east end: where the flats run out under the east bluff
def reach(a, cost_fn, hard_cap):
    """cells reachable from a without exceeding hard_cap grade (flood fill on the 4 m grid)"""
    from collections import deque
    R = np.zeros((Hg, Wd), bool); r0, c0 = int(round((a[1] - Z0) / (SP * G))), int(round((a[0] - X0) / (SP * G))); R[r0, c0] = True; q = deque([(r0, c0)])
    while q:
        r, c = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < Hg and 0 <= cc < Wd and not R[rr, cc] and cost_fn(rr, cc) != float("inf") and abs(Yg[rr, cc] - Yg[r, c]) / (math.hypot(dr, dc) * SP * G) <= hard_cap:
                R[rr, cc] = True; q.append((rr, cc))
    return R
art_e = snap_land((430.0, -120.0), lambda r, c: dWbg[r, c] >= 12)
RA = reach(art_e, cost_art, 0.12)
art_w = snap_land((-300.0, -140.0), lambda r, c: RA[r, c] and not Wg[r, c], rad=60)
P1 = astar(art_w, art_e, cost_art, grade_cap=0.07, hard_cap=0.12, window=None)
def cost_conn(r, c):
    if Wg[r, c] or obg[r, c]: return float("inf")
    return (2.0 if crg[r, c] < 6 else 0.0)
P1b = astar(art_e, snap_land(CAMPUS_GATE), cost_conn, grade_cap=0.09, hard_cap=0.14, window=80)
print("arterial", art_w, art_e, None if P1 is None else len(P1), None if P1b is None else len(P1b))
assert P1 is not None, "arterial A* failed"
art = add_road("shore_arterial", "arterial", P1 + (P1b[1:] if P1b else []), 10.0, rule="R1 follows the water at ~30 m; R4 climbs to the campus at <= 9 %")
# R1c bluff road: where the shore turns to bluff the road is cut into its toe on fill (the shelf carved above); it runs to the spit root
def cost_shelf(r, c):
    if Wg[r, c] or obg[r, c]: return float("inf")
    x, z = X0 + c * SP * G, Z0 + r * SP * G
    return 0.02 * float(seg_dist(np.array([x]), np.array([z]), WEST_SHELF)[0])
P_bl = astar(art_w, snap_land(WEST_SHELF[-1]), cost_shelf, grade_cap=0.07, hard_cap=0.14, window=60)
print("bluff road", None if P_bl is None else len(P_bl))
bluff = add_road("bluff_road", "shore_road", P_bl if P_bl else WEST_SHELF, 8.0, rule="R1c shore road cut into the bluff toe; arterial -> spit root")
# wharf road: the working wharf on the east fill hangs off the arterial's east end
P_t = astar(art_e, snap_land((455.0, -385.0)), cost_conn, grade_cap=0.06, hard_cap=0.14, window=60)
if P_t and len(P_t) > 2: add_road("wharf_road", "connector", P_t, 8.0, rule="R1 working road out along the wharf fill")
# R1b shore rail-trail: 4 m shared path on the water side of the arterial
def offset_line(P, off):
    P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    n = np.c_[-t[:, 1], t[:, 0]]; return P + n * off
A = art["xz"]
side = np.sign(np.mean(samp(dW, *offset_line(A, 12).T) - samp(dW, *offset_line(A, -12).T)))   # + = inland
trail = offset_line(A, -side * 9.5)
keep = (samp(dW, trail[:, 0], trail[:, 1]) > 4) & (trail[:, 0] < 420)
segs = np.split(trail, np.where(~keep)[0])
best = max(segs, key=len)
best = best[1:] if len(best) and not keep[np.argmin(np.hypot(*(trail - best[0]).T))] else best
roads.append(dict(id="shore_trail", type="trail", width=4.0, surface="trail_asphalt", sidewalk=False, rule="R1b rail-trail on the water side", xz=resample(best, 3.0)))

# R2 grid: only on flat ground near the water, between the arterial and Main St
art_z = lambda x: float(np.interp(x, A[np.argsort(A[:, 0]), 0], A[np.argsort(A[:, 0]), 1]))
FLAT = (SLOPE < 0.045) & (~water) & (dW > 14) & (creek_d > 5)
def flat_at(x, z): r, c = rc(x, z); return 0 <= r < H and 0 <= c < W and FLAT[r, c] and not OB[r, c] and not TESTM[r, c] and not MAIN[r, c]
def clip_line(p0, p1, step=2.0):
    """walk p0->p1, return list of runs [(start,end)] that stay on buildable flat ground; note creek/terrain stops"""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = max(2, int(L / step)); runs = []; cur = None; stops = []
    for i in range(n + 1):
        t = i / n; x = p0[0] + (p1[0] - p0[0]) * t; z = p0[1] + (p1[1] - p0[1]) * t
        ok = flat_at(x, z)
        if ok and cur is None: cur = [(x, z), (x, z)]
        elif ok: cur[1] = (x, z)
        elif cur is not None:
            r, c = rc(x, z); why = "creek" if creek_d[r, c] <= 6 else ("slope" if SLOPE[r, c] >= 0.045 else "obstacle")
            runs.append((cur[0], cur[1])); stops.append(why); cur = None
    if cur is not None: runs.append((cur[0], cur[1])); stops.append("end")
    return runs, stops
grid_x_lo, grid_x_hi = -270.0, 420.0
water_st_z = None
# parallel street ("Water St"): the E-W line halfway between the arterial and the test box/Main St that keeps the most flat run
best_z, best_len = None, 0
for zc in np.arange(-110, -14, 2.0):
    runs, _ = clip_line((grid_x_lo, zc), (grid_x_hi, zc))
    Lr = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in runs if math.hypot(b[0] - a[0], b[1] - a[1]) > 60)
    gap = min(abs(zc - art_z(x)) for x in np.arange(-250, 400, 25))
    if gap < 42: continue
    if Lr > best_len: best_len, best_z = Lr, zc
water_st_z = best_z
dead_ends = []; bridges = []; sidewalk_ends = []
runs, stops = clip_line((grid_x_lo, water_st_z), (grid_x_hi, water_st_z))
for k, ((a, b), why) in enumerate(zip(runs, stops)):
    if math.hypot(b[0] - a[0], b[1] - a[1]) < 60: continue
    rd = add_road("water_st_%d" % k, "grid", [a, b], 9.0, sidewalk=True, rule="R2 grid street parallel to the shore on the flats")
    if why == "creek": dead_ends.append(dict(xz=list(b), dir=[1, 0], why="creek"))
    elif why == "slope": sidewalk_ends.append(dict(xz=list(b), dir=[1, 0], why="slope"))
# cross streets: block length ~95 m; offset chosen so the most cross streets survive (test box, Main St row, buildings)
north_row_gaps = []
best = None
for off in range(0, 95, 1):
    cand = [x for x in np.arange(grid_x_lo + off, grid_x_hi, 95.0) if not (TEST[0] - 14 <= x <= TEST[1] + 14)]
    sc = 0
    for x in cand:
        z_top = art_z(x) + 7; z_bot = 98.0 if -48 <= x <= 168 else water_st_z
        runs, _ = clip_line((x, z_top), (x, z_bot))
        sc += max([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in runs] + [0])
    if best is None or sc > best[0]: best = (sc, off, cand)
cross_x = best[2]
for k, x in enumerate(cross_x):
    z_top = art_z(x) + 6.5; z_bot = 99.0 if -48 <= x <= 168 else water_st_z + 40
    runs, stops = clip_line((x, z_top), (x, z_bot))
    for j, ((a, b), why) in enumerate(zip(runs, stops)):
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 25: continue
        add_road("cross_%d_%d" % (k, j), "grid", [(a[0], a[1] - 6.0), b], 9.0, sidewalk=True, rule="R2 cross street; ends at the arterial (T) and Main St")
        if why == "creek": dead_ends.append(dict(xz=list(b), dir=[0, 1], why="creek"))
        elif why == "slope": sidewalk_ends.append(dict(xz=list(b), dir=[0, 1], why="slope"))
# R7 alleys: mid-block, parallel to Water St, in blocks deep enough (between Water St and the arterial)
for x0, x1 in zip(cross_x[:-1], cross_x[1:]):
    if x1 - x0 > 120: continue
    zm = (water_st_z + art_z((x0 + x1) / 2)) / 2
    if abs(water_st_z - art_z((x0 + x1) / 2)) < 60: continue
    runs, _ = clip_line((x0 + 5, zm), (x1 - 5, zm))
    for a, b in runs:
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 40: add_road("alley_%d" % int(x0), "alley", [a, b], 5.0, surface="alley", rule="R7 mid-block alley")

# R3 contour streets on the slopes beside town (west hill above the terrace, east bluff toward campus)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def contour_paths(level, win):
    x0, x1, z0, z1 = win; r0, r1 = int((z0 - Z0) / SP), int((z1 - Z0) / SP); c0, c1 = int((x0 - X0) / SP), int((x1 - X0) / SP)
    sub = ndi.gaussian_filter(Y, 4)[r0:r1, c0:c1]
    cs = plt.contour(xs[c0:c1], zs[r0:r1], sub, levels=[level]); out = []
    for seg in cs.allsegs[0]:
        if len(seg) > 10: out.append(seg)
    plt.close("all"); return out
def ok_contour_pt(x, z):
    r, c = rc(x, z)
    return not water[r, c] and SLOPE[r, c] < 0.22 and not OB[r, c] and not TESTM[r, c] and creek_d[r, c] > 4
contours = []
for name, win, levels in [("west", (-860, -400, -280, 300), (10.0, 14.0, 24.0)), ("east", (400, 760, -430, 120), (10.0, 14.0, 24.0)), ("south", (-400, 700, 130, 400), (10.0, 14.0))]:
    for lv in levels:
        for seg in contour_paths(lv, win):
            seg = resample(seg, 3.0); okm = np.array([ok_contour_pt(x, z) for x, z in seg])
            for run in np.split(seg, np.where(~okm)[0]):
                run = run[1:] if len(run) and not ok_contour_pt(*run[0]) else run
                Lr = np.hypot(*np.diff(run, axis=0).T).sum() if len(run) > 2 else 0
                if 100 <= Lr: contours.append((name, lv, run[:int(min(len(run), 700 / 3))]))
contours.sort(key=lambda t: -len(t[2]))
kept = []
_low0 = np.vstack([r["xz"] for r in roads if r["type"] in ("arterial", "grid", "shore_road", "connector")])
def _smooth(run, k=9):
    if len(run) < k + 2: return run
    pad = np.vstack([np.repeat(run[:1], k // 2, 0), run, np.repeat(run[-1:], k // 2, 0)])
    return np.c_[np.convolve(pad[:, 0], np.ones(k) / k, "valid"), np.convolve(pad[:, 1], np.ones(k) / k, "valid")]
for name, lv, run in contours:
    # a slope street only exists if it serves town: one end within 160 m of the street network
    dend = min(np.hypot(*(_low0 - run[0]).T).min(), np.hypot(*(_low0 - run[-1]).T).min())
    if dend > 160: continue
    if sum(1 for k in kept if k[0] == name) >= (2 if name == "east" else 1): continue
    if any(np.hypot(*(k[2][len(k[2]) // 2] - run).T).min() < 40 for k in kept): continue   # no stacked duplicates
    kept.append((name, lv, _smooth(run)))
for i, (name, lv, run) in enumerate(kept):
    add_road("contour_%s_%d" % (name, int(lv)), "contour", run, 7.0, rule="R3 follows the %d m contour" % lv)
# R4 connectors: from each contour street's town-side end down to the network at a 9 % grade cap
def net_pts(types):
    return np.vstack([r["xz"] for r in roads if r["type"] in types])
low = net_pts(("arterial", "grid"))
for r in [r for r in roads if r["type"] == "contour"]:
    P = r["xz"]
    end = P[0] if np.hypot(*(P[0] - [60, 0])) < np.hypot(*(P[-1] - [60, 0])) else P[-1]
    tgt = low[np.argmin(np.hypot(*(low - end).T))]
    path = astar(tuple(end), tuple(tgt), cost_conn, grade_cap=0.09, hard_cap=0.13, window=70)
    if path and len(path) > 3: add_road("conn_" + r["id"], "connector", path, 7.0, rule="R4 diagonal connector, grade cap 9 %")
# R5 stairs: where a contour street sits within 80 m of a lower street but the straight grade is > 16 %
stairs = []
for r in [r for r in roads if r["type"] == "contour"]:
    P = r["xz"]; ys = samp(Y, P[:, 0], P[:, 1]); best = None
    for i in range(0, len(P), 6):
        d = np.hypot(*(low - P[i]).T); j = np.argmin(d)
        if 25 < d[j] < 80:
            yl = float(samp(Y, low[j, 0], low[j, 1])[0]); g = (ys[i] - yl) / d[j]
            if g > 0.16 and ys[i] - yl > 6:
                if best is None or d[j] < best[0]: best = (d[j], P[i].copy(), low[j].copy(), g)
    if best:
        stairs.append(dict(id="stairs_" + r["id"], top=[float(best[1][0]), float(best[1][1])], bottom=[float(best[2][0]), float(best[2][1])], grade=round(best[3], 3), rule="R5 too steep for cars -> public stairs"))

# spit road (gravel, skateable) + link from the arterial's west end down onto the spit root
spit_line = resample(np.array(SPIT), 3.0)
def cost_spit(r, c):
    if Wg[r, c]: return float("inf")
    return 0.0
spit_pts = spit_line   # the bluff road delivers you to the spit root
add_road("spit_road", "spit", spit_pts, 6.0, surface="gravel_packed", rule="playable gravel road out to Hookline Light")

# R6 creek crossings on every road: short span -> bridge, else the street was already clipped (dead end)
for r in roads:
    P = r["xz"]; cd = samp(creek_d, P[:, 0], P[:, 1]); inside = (cd < 5.0) | (samp(inlet.astype(float), P[:, 0], P[:, 1]) > 0.5); r["bridges"] = []
    if r["type"] in ("grid", "alley"): continue
    idx = np.where(np.diff(inside.astype(int)) == 1)[0]
    for i in idx:
        j = i + 1
        while j < len(P) and inside[j]: j += 1
        span = np.hypot(*(P[min(j, len(P) - 1)] - P[i]))
        r["bridges"].append(dict(i0=int(i), i1=int(min(j, len(P) - 1)), span_m=round(float(span), 1)))
        bridges.append(dict(road=r["id"], xz=[float(P[i][0]), float(P[i][1])], span_m=round(float(span), 1)))

# ============ 3. placements by rule ============
def shore_normal(x, z):   # unit vector pointing to the water
    g = np.array([samp(dW, x + 2, z)[0] - samp(dW, x - 2, z)[0], samp(dW, x, z + 2)[0] - samp(dW, x, z - 2)[0]])
    return -g / (np.linalg.norm(g) + 1e-9)
def depth_off(x, z, n, d): return SEA - float(samp(Y, x + n[0] * d, z + n[1] * d)[0])
# pier: at the cross street (nearest the town centre x 60) whose shore end faces the deepest water 120 m out
cands = []
for x in cross_x:
    z = art_z(x); n = shore_normal(x, z - 20)
    cands.append((-(depth_off(x, z, n, 120) - 0.006 * abs(x - 60)), x, z, n))
_, px, pz, pn = sorted(cands)[0]
pn = np.array([0.0, -1.0]) if abs(pn[1]) > 0.6 else pn   # straight out from the street axis reads best
# plaza sits between the arterial and the seawall; pier root at the shoreline
shore_z_at = lambda x: float(Z0 + SP * np.argmax(~water[::-1, rc(x, 0)[1]][::-1][:rc(x, -150)[0] + 40] == False)) if False else None
zz = pz
while zz > pz - 80 and not water[rc(px, zz)]: zz -= 1.0
pier_root = (px, zz + 1.0)
plaza = dict(centre=[px, (pz - 6.0 + pier_root[1]) / 2], size=[44.0, max(14.0, (pz - 6.0) - pier_root[1])], rule="pier at the foot of the cross street facing the deepest water")
pier = dict(root=list(pier_root), dir=[float(pn[0]), float(pn[1])], length=150.0, width=12.0, deck_y=2.4, tower_at=0.92)
# ferry dock: deepest water close to shore, west of the pier, 140+ m from it
best = None
for x in np.arange(-250, 400, 6):
    if abs(x - px) < 170: continue
    z = art_z(x)
    if np.isnan(z): continue
    zz = z
    while zz > z - 120 and not (water[rc(x, zz)] and not inlet[rc(x, zz)]): zz -= 1.0
    if zz <= z - 120 or inlet[rc(x, zz + 3)]: continue
    n = shore_normal(x, zz + 3); dpt = depth_off(x, zz, n, 70)
    if best is None or dpt > best[0]: best = (dpt, x, zz, n)
_, fx, fz, fn = best
ferry = dict(root=[float(fx), float(fz + 1)], dir=[float(fn[0]), float(fn[1])], ramp_len=36.0, rule="deepest water near shore, away from the pier")
# marina: the most sheltered water (farthest from the harbour mouth), away from pier + ferry
MOUTH = np.array([310.0, -700.0])
best = None
for x in np.arange(-640, 200, 8):
    for z in np.arange(-520, -150, 8):
        r, c = rc(x, z)
        if not water[r, c] or dW[r, c] > 3 or (SEA - Y[r, c]) < 1.0: continue
        if math.hypot(x - px, z - pz) < 200 or math.hypot(x - fx, z - fz) < 160: continue
        s = math.hypot(x - MOUTH[0], z - MOUTH[1])
        if best is None or s > best[0]: best = (s, x, z)
_, mx, mz = best
marina = dict(root=[float(mx), float(mz)], dir=[float(v) for v in shore_normal(mx, mz + 0)], floats=5, rule="most sheltered corner of the bay")

# buildings: lots along grid frontages; first the two job lots
road_pts = np.vstack([np.c_[r["xz"], np.full(len(r["xz"]), r["width"] / 2)] for r in roads])
def lot_ok(cx, cz, hx, hz, rot, pad=1.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for u in np.linspace(-hx, hx, 5):
        for v in np.linspace(-hz, hz, 5):
            x = cx + u * c + v * s; z = cz - u * s + v * c
            r, cc = rc(x, z)
            if water[r, cc] or dW[r, cc] < 8 or OB[r, cc] or TESTM[r, cc] or MAIN[r, cc] or SLOPE[r, cc] > 0.08 or creek_d[r, cc] < 6: return False
            if in_test(x, z, 10): return False
            d = np.hypot(road_pts[:, 0] - x, road_pts[:, 1] - z) - road_pts[:, 2]
            if d.min() < pad: return False
            if FLATS[r, cc]: return False
    for L in lots:
        if math.hypot(L["xz"][0] - cx, L["xz"][1] - cz) < (max(hx, hz) + L["r"]) * 0.95: return False
    return True
lots = []
def front_lots(r, prop, fpw, fpd, step, limit, gap=3.5, tag=None):
    """walk a road; place props on both sides, facing the road (front +Z of the prop toward the road)"""
    P = r["xz"]; out = []
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for s in np.arange(10, d[-1] - 10, step):
        i = np.searchsorted(d, s); i = min(max(i, 1), len(P) - 1)
        t = P[i] - P[i - 1]; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]])
        for sg in (1, -1):
            off = r["width"] / 2 + (2.5 if r.get("sidewalk") else 0) + gap + fpd / 2
            c = P[i] + n * sg * off
            face = -n * sg                               # front faces the road
            rot = math.degrees(math.atan2(face[0], face[1]))
            if lot_ok(c[0], c[1], fpw / 2, fpd / 2, rot):
                L = dict(prop=prop, xz=[round(float(c[0]), 2), round(float(c[1]), 2)], rot_y=round(rot, 1), r=max(fpw, fpd) / 2, road=r["id"])
                if tag: L["job"] = tag
                lots.append(L); out.append(L)
                if len(out) >= limit: return out
    return out
grid_roads = [r for r in roads if r["type"] == "grid"]
# job 1: Corner Cafe - the grid lot nearest the pier plaza (14 x 16 m)
cafe = None
for r in sorted(grid_roads, key=lambda r: np.hypot(*(r["xz"] - [px, pz]).T).min()):
    got = front_lots(r, "job_corner_cafe", 14.0, 16.0, 3.0, 1, tag="corner_cafe")
    if got: cafe = got[0]; break
# job 2: Auto Shop on Flats Rd (18 x 22 m), west side frontage of the valley road, flat ground
auto = None
fr = dict(id="flats_rd", type="existing", width=7.0, sidewalk=False, xz=resample(np.array([p for p in road_old if -140 < p[1] < 60]), 3.0))
FLATS_SAVE = FLATS.copy(); FLATS[:] = False
got = front_lots(fr, "job_auto_shop", 18.0, 22.0, 3.0, 1, gap=6.0, tag="auto_shop")
FLATS[:] = FLATS_SAVE
auto = got[0] if got else None
# shells along the grid: storefronts near the plaza, walk-ups further out, utility sheds near the arterial west end
shell_cycle = ["town_storefront_brick", "town_corner_shop_clapboard", "town_storefront_brick", "town_walkup_apartments"]
k = 0
for r in sorted(grid_roads, key=lambda r: np.hypot(*(r["xz"] - [px, pz]).T).min()):
    for _ in range(6):
        prop = shell_cycle[k % len(shell_cycle)]; fp = CAT[prop]["footprint_m"]
        got = front_lots(r, prop, fp[0], fp[1], 4.0, 1)
        if not got: break
        k += 1
for r in [r for r in roads if r["type"] == "contour"]:
    for _ in range(4):
        got = front_lots(r, "town_walkup_apartments", 14, 12, 9.0, 1, gap=5.0)
        if not got: break
# porch lights on walk-ups (2700 K) via the builder; lamps by road type and bulb
lamps = []
def lamp_line(r, spacing, kind, side_alt=True, start=8.0):
    P = r["xz"]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = 0
    for s in np.arange(start, d[-1] - 4, spacing):
        i = min(max(np.searchsorted(d, s), 1), len(P) - 1)
        t = P[i] - P[i - 1]; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]])
        sg = 1 if (k % 2 == 0 or not side_alt) else -1; k += 1
        c = P[i] + n * sg * (r["width"] / 2 + (2.0 if r.get("sidewalk") else 0.8))
        if in_test(c[0], c[1], 3): continue
        face = -n * sg; rot = math.degrees(math.atan2(face[0], face[1]))
        lamps.append(dict(xz=[round(float(c[0]), 2), round(float(c[1]), 2)], rot_y=round(rot, 1), kind=kind, road=r["id"]))
KINDS = {"sodium": dict(kelvin=2100, color="#FF9E45", energy=6.0, range=24.0),
         "led_cool": dict(kelvin=4000, color="#FFE6CC", energy=4.5, range=26.0),
         "led_warm": dict(kelvin=3000, color="#FFD0A0", energy=4.5, range=22.0),
         "porch": dict(kelvin=2700, color="#FFC48A", energy=1.4, range=7.0)}
for r in roads:
    if r["type"] == "arterial": lamp_line(r, 34, "led_cool")
    elif r["type"] == "grid": lamp_line(r, 30, "sodium")
    elif r["type"] in ("contour", "connector"): lamp_line(r, 40, "led_warm" if hash(r["id"]) % 3 else "sodium")
    elif r["type"] == "spit": lamp_line(r, 60, "led_warm", side_alt=False)
    elif r["type"] == "trail": pass
# mix bulbs on the grid like a real town that changed bulbs over the years: every 4th grid lamp is an LED retrofit
gi = 0
for L in lamps:
    if L["kind"] == "sodium" and L["road"].startswith(("cross", "water")):
        gi += 1
        if gi % 4 == 0: L["kind"] = "led_warm"

# ============ 4. flatten terrain under roads, plaza, lots; write everything ============
Yf = Y.copy()
def flatten_corridor(P, half, blend, target=None):
    P = np.asarray(P, float); ycen = target if target is not None else samp(Y, P[:, 0], P[:, 1])
    ycen = ndi.gaussian_filter1d(ycen, 4, mode="nearest") if target is None else ycen
    xmin, xmax = P[:, 0].min() - half - blend, P[:, 0].max() + half + blend; zmin, zmax = P[:, 1].min() - half - blend, P[:, 1].max() + half + blend
    r0, r1 = max(0, rc(0, zmin)[0]), min(H, rc(0, zmax)[0] + 1); c0, c1 = max(0, rc(xmin, 0)[1]), min(W, rc(xmax, 0)[1] + 1)
    sx_, sz_ = XX[r0:r1, c0:c1], ZZ[r0:r1, c0:c1]
    best_d = np.full(sx_.shape, 1e9); best_y = np.zeros(sx_.shape)
    for i in range(len(P) - 1):
        ax, az = P[i]; bx, bz = P[i + 1]; vx, vz = bx - ax, bz - az; L2 = vx * vx + vz * vz + 1e-9
        t = np.clip(((sx_ - ax) * vx + (sz_ - az) * vz) / L2, 0, 1); d = np.hypot(sx_ - (ax + t * vx), sz_ - (az + t * vz))
        m = d < best_d; best_d = np.where(m, d, best_d); best_y = np.where(m, ycen[i] * (1 - t) + ycen[i + 1] * t, best_y)
    wgt = 1 - smoothstep(half, half + blend, best_d)
    sub = Yf[r0:r1, c0:c1]; land = sub > SEA + 0.2
    Yf[r0:r1, c0:c1] = np.where(land | (best_d < half), sub * (1 - wgt) + (best_y - 0.05) * wgt, sub)
    return ycen
for r in roads:
    if r["type"] in ("existing",): continue
    yc = flatten_corridor(r["xz"], r["width"] / 2 + (2.5 if r.get("sidewalk") else 0.6), 6.0)
    r["y"] = [round(float(v), 3) for v in yc]
for L in lots + [dict(xz=plaza["centre"], r=max(plaza["size"]) / 2)]:
    cx, cz = L["xz"]; y0 = float(samp(Y, cx, cz)[0])
    d = np.hypot(XX - cx, ZZ - cz); wgt = 1 - smoothstep(L["r"] + 1, L["r"] + 8, d)
    Yf = np.where((wgt > 0) & (Yf > SEA + 0.2), Yf * (1 - wgt) + y0 * wgt, Yf)
# re-sample road y on the final terrain (ribbons sit 6 cm above)
for r in roads:
    if r["type"] != "existing": r["y"] = [round(float(v), 3) for v in samp(Yf, r["xz"][:, 0], r["xz"][:, 1])]
Y = Yf
water = Y < SEA; dW = ndi.distance_transform_edt(~water) * SP
q = np.clip(np.round((Y - YMIN) / (YMAX - YMIN) * 65535), 0, 65535).astype("<u2")
q.tofile(os.path.join(KIT, "terrain", "valley_heightmap.r16"))
np.save(os.path.join(KIT, "data", "_height_f32.npy"), (YMIN + q / 65535.0 * (YMAX - YMIN)).astype(np.float32))
meta = dict(M); meta["harbor"] = {"sea_y": SEA, "built_by": "tools/harbor_build.py (Dec 11 2026)", "backup": "terrain/backup_pre_harbor_dec11/"}
json.dump(meta, open(os.path.join(KIT, "terrain", "heightmap_meta.json"), "w"), indent=1)
# masks: R road (asphalt), G town ground / gravel beach & spit, B trail df (unchanged), A wetland (unchanged)
MK = np.asarray(Image.open(os.path.join(BK, "terrain_masks.png"))).astype(np.float32) / 255
R_, G_ = MK[..., 0].copy(), MK[..., 1].copy()
R_[Y < SEA + 0.4] = 0
def raster_road(P, half, chan, val=1.0, feather=1.5):
    P = np.asarray(P, float)
    xmin, xmax = P[:, 0].min() - half - 4, P[:, 0].max() + half + 4; zmin, zmax = P[:, 1].min() - half - 4, P[:, 1].max() + half + 4
    r0, r1 = max(0, rc(0, zmin)[0]), min(H, rc(0, zmax)[0] + 1); c0, c1 = max(0, rc(xmin, 0)[1]), min(W, rc(xmax, 0)[1] + 1)
    d = seg_dist(XX[r0:r1, c0:c1], ZZ[r0:r1, c0:c1], [tuple(p) for p in P])
    chan[r0:r1, c0:c1] = np.maximum(chan[r0:r1, c0:c1], val * (1 - smoothstep(half - feather, half + feather, d)))
for r in roads:
    if r["type"] in ("spit",): raster_road(r["xz"], r["width"] / 2 + 1, G_)
    elif r["type"] == "trail": raster_road(r["xz"], r["width"] / 2 + 0.5, R_, 0.8)
    else: raster_road(r["xz"], r["width"] / 2 + (2.5 if r.get("sidewalk") else 0.8), R_)
beach = (~water) & (dW < 14) & (Y < SEA + 3.5)
G_ = np.maximum(G_, beach.astype(np.float32) * 0.95)
G_ = np.maximum(G_, ((ndi.distance_transform_edt(~(seg_dist(XX, ZZ, SPIT) < 22)) * SP) < 1).astype(np.float32))
for L in lots:
    d = np.hypot(XX - L["xz"][0], ZZ - L["xz"][1]); G_ = np.maximum(G_, (1 - smoothstep(L["r"] + 1, L["r"] + 4, d)).astype(np.float32))
G_ = np.maximum(G_, (tw > 0.5).astype(np.float32))
MK2 = np.stack([R_, G_, MK[..., 2], MK[..., 3]], -1)
Image.fromarray((np.clip(MK2, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(KIT, "terrain", "terrain_masks.png"))
# features: road truncated at the sea, lamps under water dropped, sea level recorded
fe = json.loads(json.dumps(FE))
fe["road"]["points_xyz"] = [p for p in fe["road"]["points_xyz"] if float(samp(Y, p[0], p[2])[0]) > SEA + 0.5]
fe["lamps"] = [p for p in fe["lamps"] if float(samp(Y, p[0], p[2])[0]) > SEA + 0.5]
fe["sea"] = {"y": SEA}
json.dump(fe, open(os.path.join(KIT, "data", "features.json"), "w"), indent=1)
# driftwood on the spit's strait-side beach + a few on the bay side
rng = np.random.default_rng(11); drift = []
for s in np.linspace(0.04, 0.96, 46):
    i = int(s * (len(spit_line) - 1)); p = spit_line[i]; t = spit_line[min(i + 1, len(spit_line) - 1)] - spit_line[max(i - 1, 0)]
    t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]])
    for sg in (1, -1):
        if rng.random() < (0.75 if sg == 1 else 0.35):
            for _ in range(10):
                o = rng.uniform(9.0, 17.0); c = p + n * sg * o
                yb = float(samp(Y, c[0], c[1])[0])
                if SEA + 0.2 < yb < SEA + 2.6: break
            else: continue
            drift.append(dict(prop="driftwood_log_" + "ab"[rng.integers(2)], xz=[round(float(c[0]), 2), round(float(c[1]), 2)],
                              rot_y=round(float(math.degrees(math.atan2(t[0], t[1])) + rng.uniform(-35, 35)), 1), scale=round(float(rng.uniform(0.8, 1.35)), 2)))
tip = spit_line[-1]; tdir = spit_line[-1] - spit_line[-4]; tdir /= np.linalg.norm(tdir)
light = dict(xz=[round(float(tip[0] + tdir[0] * 10), 2), round(float(tip[1] + tdir[1] * 10), 2)])
out = dict(kit="Graphy 2 World Graphics Kit", version="2026-12-11", license="original (ours)", sea_y=SEA,
           units="metres, +X east, +Z south, +Y up",
           rules={"R1": "shore arterial keeps ~30 m from the water (cost field on distance-to-water); never in it",
                  "R1b": "rail-trail runs on the water side of the arterial",
                  "R2": "tight grid ONLY on flat ground (slope < 4.5 %) near the water; streets clip where the flat ends",
                  "R3": "streets on slopes follow contours (16/30 m west, 18/32 m east), split where too steep",
                  "R4": "connectors at <= 9 % grade from the slope streets to the flats (A*, so they go diagonal / switchback)",
                  "R5": "where the straight link is > 16 % and > 6 m of rise -> public stairs instead of a road",
                  "R6": "creeks break streets: on curvy roads a short span becomes a bridge; grid streets dead-end at the ravine",
                  "R7": "mid-block alleys in deep blocks", "R8": "sidewalks only on the flat grid; they end where the street leaves it",
                  "placement": "pier at the cross street facing the deepest water; ferry at the deepest water near shore away from the pier; marina in the most sheltered corner; cafe on the grid lot nearest the pier; auto shop on Flats Rd"},
           roads=[dict({k: v for k, v in r.items() if k not in ("xz",)}, xz=[[round(float(a), 2), round(float(b), 2)] for a, b in r["xz"]]) for r in roads],
           stairs=stairs, dead_ends=dead_ends, sidewalk_ends=sidewalk_ends, bridges=bridges,
           waterfront=dict(pier=pier, plaza=plaza, ferry=ferry, marina=marina,
                           seawall=dict(x0=float(px - 260), x1=float(px + 260), note="seawall wherever the arterial is within 45 m of the water east of the marina"),
                           ferry_skyline=dict(docked=True, distant=[[980.0, -1650.0, 28.0]], island_city=dict(z=-2900.0, x0=-1600.0, x1=2400.0, height=55.0))),
           spit=dict(line=[[round(float(a), 2), round(float(b), 2)] for a, b in spit_line], light=light, driftwood=drift),
           terrace=dict(kind="east_wharf_fill", rect_x0x1z0z1=list(WHARF), centre=list(TER_C), y=TER_Y),
           lots=lots, lamps=lamps, lamp_kinds=KINDS,
           jobs=dict(corner_cafe=cafe, auto_shop=auto))
# test box audit
bad = []
for r in out["roads"]:
    for x, z in r["xz"]:
        if in_test(x, z, 0): bad.append(r["id"]); break
for L in lots + lamps:
    if in_test(*L["xz"], 0): bad.append(L.get("prop", "lamp"))
out["test_box_violations"] = bad
json.dump(out, open(os.path.join(KIT, "districts", "harbor_layout.json"), "w"), indent=1)
print("roads", len(roads), {t: sum(1 for r in roads if r["type"] == t) for t in set(r["type"] for r in roads)})
print("road km", round(sum(np.hypot(*np.diff(r["xz"], axis=0).T).sum() for r in roads) / 1000, 2))
print("water_st_z", water_st_z, "cross_x", [round(x, 1) for x in cross_x])
print("pier", pier["root"], "ferry", ferry["root"], "marina", marina["root"], "cafe", cafe and cafe["xz"], "auto", auto and auto["xz"])
print("stairs", len(stairs), "dead_ends", len(dead_ends), "bridges", len(bridges), "sidewalk_ends", len(sidewalk_ends))
print("lots", len(lots), "lamps", len(lamps), {k: sum(1 for L in lamps if L["kind"] == k) for k in KINDS}, "driftwood", len(drift))
print("water km2", round(water.sum() * SP * SP / 1e6, 3), "test box violations", bad)
