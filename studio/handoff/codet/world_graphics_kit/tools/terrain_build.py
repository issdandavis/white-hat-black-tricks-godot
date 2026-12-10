"""Build the compressed Issaquah-style valley ("Harbor Valley") from our USGS 3DEP data (public domain).
Warhorse method: keep the valley floor + road corridor at true horizontal scale, cut the empty forest bands
(outer bands compressed), scale heights above the valley floor by 0.45, then carve: town pad, valley road,
creek/gully (from flow accumulation), a wetland basin, and a trail re-graded to ~5-6 % median / 18 % cap that
climbs to an overlook clearing with a sightline to the town.
Outputs (../terrain, ../data): valley_heightmap.r16 + heightmap_meta.json, terrain_masks.png (R road, G town pad, B trail distance/16 m,
A wetland), terrain_moisture.png, features.json (trail, bridge, overlook, lamps, lots, stats), hillshade preview.
Conventions (Codet world_build): metres, +x east, +z south, +y up. Row 0 = north (min_z), col 0 = west (min_x).
usage: python3 terrain_build.py"""
import json, os, heapq, math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(os.path.join(HERE, ".."))
TOPO = os.path.abspath(os.path.join(KIT, "..", "research", "issaquah_topo"))
OUT_T = os.path.join(KIT, "terrain"); OUT_D = os.path.join(KIT, "data")
rng = np.random.default_rng(1909)
# ---------------- 1. source DEM ----------------
m = json.load(open(os.path.join(TOPO, "issaquah_heightmap_10m.json"))); SW, SH = m["size_px"]; CELL = m["metres_per_px"]
dem = np.fromfile(os.path.join(TOPO, "issaquah_heightmap_10m.r16"), dtype="<u2").reshape(SH, SW).astype(np.float64)
dem = dem * m["height_scale_m"] / 65535.0 + m["height_offset_m"]
DOWN = (960, 1000)                       # downtown (Front St & Sunset Way) in source px, 32.7 m
CX, CZ = DOWN[0] - 30, DOWN[1] - 10      # centre the true-scale band on the valley floor (it lies west of downtown)
# ---------------- 2. compression (separable piecewise warp) ----------------
SIZE = 2048.0; N = 1025; SP = SIZE / (N - 1)            # 2 m spacing
MIN_X, MIN_Z = -SIZE / 2, -SIZE / 2
def warp(w, keep, total_src):
    """world offset w (m from centre) -> source offset (m): 1:1 inside +-keep, then a smooth ramp into a constant
    compression so that +-SIZE/2 maps to +-total_src/2 (derivative is continuous, no crease at the seam)."""
    fa = np.linspace(0, SIZE / 2, 4097); t = np.clip((fa - keep) / 150.0, 0, 1); sm = t * t * (3 - 2 * t)
    I = np.r_[0, np.cumsum((sm[1:] + sm[:-1]) / 2 * np.diff(fa))]
    k = 1 + (total_src / 2 - SIZE / 2) / I[-1]
    F = fa + (k - 1) * I
    return np.sign(w) * np.interp(np.abs(w), fa, F)
xs = MIN_X + np.arange(N) * SP; zs = MIN_Z + np.arange(N) * SP
KEEP_X, SRC_X = 380.0, 6000.0        # W-E: 0.76 km true-scale floor band, 6 km of source (Squak to Tiger foothills) squeezed into 2.05 km
KEEP_Z, SRC_Z = 450.0, 5400.0        # N-S along the valley spine: 0.9 km true scale, 5.4 km of source (plateau to the Squak-Tiger saddle)
sx = CX + warp(xs, KEEP_X, SRC_X) / CELL
sz = CZ + warp(zs, KEEP_Z, SRC_Z) / CELL
GX, GZ = np.meshgrid(sx, sz)
h = ndi.map_coordinates(dem, [GZ, GX], order=3, mode="nearest")
# ---------------- 3. height compression above the valley floor ----------------
FLOOR = 34.0
h = np.where(h > FLOOR, FLOOR + 0.45 * (h - FLOOR), h)
# fine relief so the 2 m grid isn't a smooth 10 m interpolation: two octaves, stronger on slopes
gy, gx = np.gradient(h, SP); slope = np.hypot(gx, gy)
def fbm(scale_px, amp, seed):
    r = np.random.default_rng(seed).standard_normal((N // scale_px + 3, N // scale_px + 3))
    return ndi.zoom(r, scale_px, order=3)[:N, :N] * amp
detail = fbm(12, 0.55, 3) + fbm(4, 0.18, 4)
h = h + detail * np.clip(0.25 + slope * 2.0, 0, 1.2)
# ---------------- 4. town pad + valley road ----------------
W2 = lambda x, z: (int(round((z - MIN_Z) / SP)), int(round((x - MIN_X) / SP)))   # world -> (row, col)
X, Z = np.meshgrid(xs, zs)
# pick the pad: flattest low ground near the centre
score = ndi.uniform_filter(np.hypot(*np.gradient(h, SP)), 60) * 50 + ndi.uniform_filter(h, 60) * 0.1 + np.hypot(X, Z) / 400
score[(np.abs(X) > 450) | (np.abs(Z) > 450)] = 1e9
r0, c0 = np.unravel_index(np.argmin(score), score.shape)
PADX, PADZ = float(xs[c0]), float(zs[r0])
# shift the world so the pad centre is near (60, 40) -> Codet's 120x80 m test town fits on it
SHIFT_X, SHIFT_Z = 60.0 - PADX, 40.0 - PADZ
PAD_C = (60.0, 40.0); PAD_HALF = (210.0, 160.0)
Xw, Zw = X + SHIFT_X, Z + SHIFT_Z     # world coordinates of each heightmap cell after the shift (bounds move too)
MIN_XW, MIN_ZW = MIN_X + SHIFT_X, MIN_Z + SHIFT_Z
pad_h = float(np.median(h[(np.abs(Xw - PAD_C[0]) < 80) & (np.abs(Zw - PAD_C[1]) < 80)]))
def rrect(cx, cz, hx, hz, r, feather):
    dx = np.maximum(np.abs(Xw - cx) - (hx - r), 0); dz = np.maximum(np.abs(Zw - cz) - (hz - r), 0)
    d = np.hypot(dx, dz) - r
    return np.clip(1 - d / feather, 0, 1)
pad = rrect(PAD_C[0], PAD_C[1], PAD_HALF[0], PAD_HALF[1], 40, 70)
pad_core = rrect(PAD_C[0], PAD_C[1], PAD_HALF[0], PAD_HALF[1], 40, 1)
h = h * (1 - pad ** 0.7) + pad_h * pad ** 0.7
# valley road: follows the valley spine N-S (lowest ground per row), smoothed, grade-capped, 12 m wide asphalt
rows = np.arange(N); road_x = np.empty(N)
for r in rows:
    w = np.where(np.abs(Xw[r] - PAD_C[0]) < 380, h[r], 1e9); road_x[r] = Xw[r, np.argmin(w)]
road_x = ndi.gaussian_filter1d(road_x, 60); road_x = road_x * 0.35 + (PAD_C[0] - 60) * 0.65      # hug the pad's west side
road_z = Zw[:, 0]
road_y = np.array([h[r, int(np.clip(round((road_x[r] - MIN_XW) / SP), 0, N - 1))] for r in rows])
road_y = ndi.gaussian_filter1d(road_y, 25)
for _ in range(200):                                    # cap 6 % (arterial p90 ~8 %)
    d = np.diff(road_y); cap = 0.06 * SP
    road_y[1:] = np.minimum(road_y[1:], road_y[:-1] + cap); road_y[:-1] = np.minimum(road_y[:-1], road_y[1:] + cap)
    road_y[1:] = np.maximum(road_y[1:], road_y[:-1] - cap)
dist_road = np.abs(Xw - road_x[:, None])
road_core = np.clip(1 - (dist_road - 6) / 1.0, 0, 1)
road_bank = np.clip(1 - (dist_road - 6) / 26, 0, 1) ** 1.5
h = h * (1 - road_bank) + road_y[:, None] * road_bank
# ---------------- 5. flow accumulation -> creek + gully ----------------
F = 4; hs = h[::F, ::F]; n2 = hs.shape[0]
# priority-flood fill, D8 directions
filled = hs.copy(); done = np.zeros_like(hs, bool); pq = []
for r in range(n2):
    for c in (0, n2 - 1): heapq.heappush(pq, (filled[r, c], r, c)); done[r, c] = True
for c in range(1, n2 - 1):
    for r in (0, n2 - 1): heapq.heappush(pq, (filled[r, c], r, c)); done[r, c] = True
order = []
NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
rec = -np.ones((n2, n2, 2), int)
while pq:
    e, r, c = heapq.heappop(pq); order.append((r, c))
    for dr, dc in NB:
        rr, cc = r + dr, c + dc
        if 0 <= rr < n2 and 0 <= cc < n2 and not done[rr, cc]:
            done[rr, cc] = True; filled[rr, cc] = max(hs[rr, cc], e + 1e-4); rec[rr, cc] = (r, c); heapq.heappush(pq, (filled[rr, cc], rr, cc))
acc = np.ones((n2, n2))
for r, c in reversed(order):
    pr, pc = rec[r, c]
    if pr >= 0: acc[pr, pc] += acc[r, c]
acc_full = ndi.zoom(np.log1p(acc), F, order=1)[:N, :N]
T_CH = 2200                             # upstream area threshold (cells of 16 m2): ~3.5 ha
chan = acc > T_CH
# trace channel cells into polylines (heads -> downstream), then smooth them so creeks bend instead of stair-stepping
donors = np.zeros((n2, n2), int)
for r, c in zip(*np.nonzero(chan)):
    pr, pc = rec[r, c]
    if pr >= 0 and chan[pr, pc]: donors[pr, pc] += 1
seen = np.zeros((n2, n2), bool); lines = []
for r, c in zip(*np.nonzero(chan & (donors == 0))):
    L = [(r, c)]
    while True:
        seen[r, c] = True; pr, pc = rec[r, c]
        if pr < 0: break
        L.append((pr, pc))
        if seen[pr, pc]: break
        r, c = pr, pc
    if len(L) > 6: lines.append(L)
CH_P, CH_A = [], []; CREEK_LINES = []
for L in lines:
    pts = np.array([[MIN_X + c * F * SP + SHIFT_X, MIN_Z + r * F * SP + SHIFT_Z] for r, c in L], float)
    aa = np.array([acc[r, c] for r, c in L], float)
    if len(pts) > 8:
        sm = np.c_[ndi.gaussian_filter1d(pts[:, 0], 3, mode="nearest"), ndi.gaussian_filter1d(pts[:, 1], 3, mode="nearest")]
        sm[-1] = pts[-1]; pts = sm
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; ss = np.arange(0, seg[-1], 1.5)
    CH_P.append(np.c_[np.interp(ss, seg, pts[:, 0]), np.interp(ss, seg, pts[:, 1])]); CH_A.append(np.interp(ss, seg, aa))
    if aa.max() > T_CH * 2.5: CREEK_LINES.append({'xz': np.round(CH_P[-1][::2], 2).tolist(), 'acc': np.round(CH_A[-1][::2]).tolist()})
CH_P = np.vstack(CH_P); CH_A = np.concatenate(CH_A)
from scipy.spatial import cKDTree
ct = cKDTree(CH_P); dch, ich = ct.query(np.c_[(X + SHIFT_X).ravel(), (Z + SHIFT_Z).ravel()], distance_upper_bound=40)
dch = dch.reshape(N, N); ich = np.minimum(ich.reshape(N, N), len(CH_A) - 1); dch[~np.isfinite(dch)] = 40
la = np.clip((np.log(CH_A[ich]) - math.log(T_CH)) / (math.log(acc.max()) - math.log(T_CH)), 0, 1)
chan_full = (dch < 1.5 + 2.5 * la)
pad_core_full = pad_core
width = 2.5 + 5.0 * la; depth = (1.2 + 3.2 * la) * np.clip(0.6 + slope * 3, 0.6, 1.6)
carve = depth * np.clip(1 - (dch / (width * 1.6)) ** 2, 0, 1) ** 1.3
carve *= (1 - road_core) * (1 - pad_core)
chan_full &= pad_core < 0.5
h -= carve
# ---------------- 6. wetland basin at the north (lake-ward) end of the valley ----------------
wr = int(N * 0.12); wc = int(np.clip(round((road_x[wr] - 140 - MIN_XW) / SP), 0, N - 1))
# drift to the lowest nearby ground
sub = h[max(0, wr - 60):wr + 60, max(0, wc - 90):wc + 90]; a, b = np.unravel_index(np.argmin(sub), sub.shape)
wr, wc = max(0, wr - 60) + a, max(0, wc - 90) + b
WET_C = (float(Xw[wr, wc]), float(Zw[wr, wc]))
dw = np.hypot((Xw - WET_C[0]) / 1.0, (Zw - WET_C[1]) / 0.75)
wet = np.clip(1 - (dw - 70) / 70, 0, 1) * (1 - road_core)
WATER_Y = float(min(h[wr, wc], road_y[wr] - 1.6)) - 0.4
h = h * (1 - wet) + np.minimum(h, WATER_Y - 0.35 + 0.9 * np.clip((dw - 30) / 90, 0, 1) + 0.25 * fbm(6, 1.0, 9)) * wet
# ---------------- 7. trail: trailhead -> (across the gully) -> overlook, A* with grade cost ----------------
G = 2; hg = h[::G, ::G]; ng = hg.shape[0]; cellg = SP * G
def to_g(x, z): return int(round((z - MIN_ZW) / cellg)), int(round((x - MIN_XW) / cellg))
def to_w(r, c): return MIN_XW + c * cellg, MIN_ZW + r * cellg
# overlook: 60-110 m above the pad, 450-900 m from the pad centre, max height with a clear line of sight to the pad centre
pad_eye = np.array([PAD_C[0], pad_h + 2, PAD_C[1]])
best = None
cand = np.argwhere((hg > pad_h + 60) & (hg < pad_h + 110))
rng.shuffle(cand)
for r, c in cand[:3000]:
    x, z = to_w(r, c); dd = math.hypot(x - PAD_C[0], z - PAD_C[1])
    if not (450 < dd < 900): continue
    if x > PAD_C[0] - 330: continue      # west wall (Squak side): the trail has to bridge the west-side creek
    p = np.array([x, hg[r, c] + 1.7, z]); ok = True
    for t in np.linspace(0.05, 0.95, 40):
        q = p + (pad_eye - p) * t; rr, cc = to_g(q[0], q[2])
        if hg[np.clip(rr, 0, ng - 1), np.clip(cc, 0, ng - 1)] > q[1] - 1.0: ok = False; break
    if not ok: continue
    rise = hg[r, c] - pad_h
    sc = hg[r, c] - dd * 0.02 - 900 * max(0.0, rise / dd - 0.06)   # keep the straight-line climb near 6-7 %: fewer switchbacks
    if best is None or sc > best[0]: best = (sc, r, c)
_, orr, occ = best; OVER = to_w(orr, occ)
# trailhead: the pad edge facing the overlook
ang = math.atan2(OVER[1] - PAD_C[1], OVER[0] - PAD_C[0])
TH = (PAD_C[0] + math.cos(ang) * (PAD_HALF[0] - 15) * 0.98, PAD_C[1] + math.sin(ang) * (PAD_HALF[1] - 15) * 0.98)
TH = (float(np.clip(TH[0], PAD_C[0] - PAD_HALF[0] + 20, PAD_C[0] + PAD_HALF[0] - 20)), float(np.clip(TH[1], PAD_C[1] - PAD_HALF[1] + 20, PAD_C[1] + PAD_HALF[1] - 20)))
chan_g = chan_full[::G, ::G]
def astar(a, b, cap=0.18, soft=0.055):
    (ar, ac), (br, bc) = a, b
    INF = 1e18; dist = np.full((ng, ng), INF); prev = -np.ones((ng, ng), np.int64)
    dist[ar, ac] = 0; pq = [(0.0, 0.0, ar, ac)]
    NB16 = [(dr, dc) for dr in range(-2, 3) for dc in range(-2, 3) if (dr, dc) != (0, 0) and math.gcd(abs(dr), abs(dc)) == 1]
    while pq:
        _, d, r, c = heapq.heappop(pq)
        if (r, c) == (br, bc): break
        if d > dist[r, c] + 1e-9: continue
        for dr, dc in NB16:
            rr, cc = r + dr, c + dc
            if not (0 <= rr < ng and 0 <= cc < ng): continue
            L = math.hypot(dr, dc) * cellg; g = abs(hg[rr, cc] - hg[r, c]) / L
            if g > cap: continue
            cost = L * (1 + 110 * max(0.0, g - soft) ** 1.0 + 8 * (chan_g[rr, cc] and not chan_g[r, c]))
            nd = d + cost + 0.15 * math.hypot(rr - br, cc - bc) * cellg * 0
            if nd < dist[rr, cc]:
                dist[rr, cc] = nd; prev[rr, cc] = r * ng + c; heapq.heappush(pq, (nd + math.hypot(rr - br, cc - bc) * cellg * 0.98, nd, rr, cc))
    path = []; cur = br * ng + bc
    if prev[br, bc] < 0: return None
    while cur >= 0:
        r, c = divmod(int(cur), ng); path.append((r, c)); cur = prev[r, c] if (r, c) != (ar, ac) else -1
    return path[::-1]
print("TH", TH, "OVER", OVER, "TH g", to_g(*TH), "OV g", to_g(*OVER), "hg", hg[to_g(*TH)], hg[to_g(*OVER)], "ng", ng)
# creek crossing waypoint: a well-carved stretch of creek, away from the road, roughly between trailhead and overlook
def carve_at(x, z): return float(ndi.map_coordinates(carve, [[(z - MIN_ZW) / SP], [(x - MIN_XW) / SP]], order=1)[0])
def road_dist(x, z): return abs(x - road_x[int(np.clip(round((z - MIN_ZW) / SP), 0, N - 1))])
best_x = None
for k in range(0, len(CH_P), 3):
    x, z = CH_P[k]; a = CH_A[k]
    if a < T_CH * 3 or road_dist(x, z) < 70: continue
    d1 = math.hypot(x - TH[0], z - TH[1]); d2 = math.hypot(x - OVER[0], z - OVER[1])
    if not (70 < d1 < 420): continue
    if abs(x - PAD_C[0]) < PAD_HALF[0] + 25 and abs(z - PAD_C[1]) < PAD_HALF[1] + 25: continue
    cv0 = carve_at(x, z)
    if cv0 < 1.2: continue
    sc = d1 + d2 - 40 * cv0
    if best_x is None or sc < best_x[0]: best_x = (sc, k)
pts = None
if best_x:
    k = best_x[1]; cx_, cz_ = CH_P[k]
    tg = CH_P[min(k + 4, len(CH_P) - 1)] - CH_P[max(k - 4, 0)]; tg /= np.linalg.norm(tg) + 1e-9
    perp = np.array([-tg[1], tg[0]])
    if np.dot(perp, np.array(TH) - np.array([cx_, cz_])) < 0: perp = -perp      # A on the trailhead side
    A = (cx_ + perp[0] * 8, cz_ + perp[1] * 8); B = (cx_ - perp[0] * 8, cz_ - perp[1] * 8)
    p1 = astar(to_g(*TH), to_g(*A)); p2 = astar(to_g(*B), to_g(*OVER))
    if p1 and p2:
        n_lin = 6; lin = [to_g(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t) for t in np.linspace(0, 1, n_lin)]
        pts = p1 + lin[1:-1] + p2
        print("CROSSING", (round(cx_), round(cz_)), "carve", round(carve_at(cx_, cz_), 2))
if pts is None:
    pts = astar(to_g(*TH), to_g(*OVER))
assert pts, "no trail found"
P = np.array([[*to_w(r, c)] for r, c in pts])
# smooth (Chaikin x3) and resample every 1 m
for _ in range(3):
    Q = [P[0]]
    for a, b in zip(P[:-1], P[1:]): Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
    Q.append(P[-1]); P = np.array(Q)
seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; S = np.arange(0, seg[-1], 1.0)
P = np.c_[np.interp(S, seg, P[:, 0]), np.interp(S, seg, P[:, 1])]
# relax the grid zig-zag: gaussian on the 1 m polyline (sigma 5 m), endpoints pinned, then resample again
P2 = np.c_[ndi.gaussian_filter1d(P[:, 0], 5, mode="nearest"), ndi.gaussian_filter1d(P[:, 1], 5, mode="nearest")]
w_end = np.clip(np.minimum(np.arange(len(P)), np.arange(len(P))[::-1]) / 10.0, 0, 1)[:, None]
P = P * (1 - w_end) + P2 * w_end
seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; S = np.arange(0, seg[-1], 1.0)
P = np.c_[np.interp(S, seg, P[:, 0]), np.interp(S, seg, P[:, 1])]
def sample(hh, x, z):
    return ndi.map_coordinates(hh, [[(z - MIN_ZW) / SP], [(x - MIN_XW) / SP]], order=1)[0]
prof = np.array([sample(h, x, z) for x, z in P]); prof = ndi.gaussian_filter1d(prof, 6)
def grade_cap(pr, cap):
    # Lipschitz clamp: sequential forward then backward sweep (each pair is checked against its final neighbour)
    pr = pr.copy()
    for k in range(1, len(pr)): pr[k] = min(max(pr[k], pr[k - 1] - cap), pr[k - 1] + cap)
    for k in range(len(pr) - 2, -1, -1): pr[k] = min(max(pr[k], pr[k + 1] - cap), pr[k + 1] + cap)
    return pr
prof = grade_cap(prof, 0.17)                           # 17 % per metre -> every 30 m window stays under the 18 % cap
# the bridge: where the trail crosses a creek channel (deepest carve along the path)
cv = np.array([sample(carve, x, z) for x, z in P])
bridge = None
if cv.max() > 0.6:
    i = int(np.argmax(cv)); j0 = max(0, i - 6); j1 = min(len(P) - 1, i + 6)
    deck = max(prof[j0], prof[j1]); prof[j0:j1 + 1] = np.maximum(prof[j0:j1 + 1], deck)   # profile stays at deck height over the span
    d = P[j1] - P[j0]; bridge = {"x": float(P[i, 0]), "z": float(P[i, 1]), "y": float(deck), "rot_y": float(math.degrees(math.atan2(d[0], d[1]))),
                                 "span_m": float(math.hypot(*d)), "trail_s": int(i)}
prof = grade_cap(prof, 0.17)                           # re-cap after the deck edit
if bridge: bridge["y"] = float(prof[bridge["trail_s"]])
# carve/fill the trail strip (1.1 m flat, banks to 4 m) but leave the creek open under the bridge
from scipy.spatial import cKDTree
tree = cKDTree(P); cells = np.c_[Xw.ravel(), Zw.ravel()]
dtr, itr = tree.query(cells, distance_upper_bound=6.0); dtr = dtr.reshape(N, N); itr = itr.reshape(N, N)
ok = np.isfinite(dtr); ty = np.zeros_like(h); ty[ok] = prof[np.minimum(itr[ok], len(prof) - 1)]
wt = np.clip(1 - (dtr - 1.1) / 2.9, 0, 1) * ok
if bridge:
    under = ok & (np.abs(itr - bridge["trail_s"]) < 7)
    wt[under] = 0.0
h = h * (1 - wt) + ty * wt
trail_mask = np.clip(1 - (dtr - 0.8) / 1.0, 0, 1) * ok
trail_mask[ok & (np.abs(itr - (bridge["trail_s"] if bridge else -99)) < 7)] = 0
# B channel of terrain_masks.png = distance to the trail centreline / 16 m (a distance field interpolates sharply
# under bilinear filtering, so the shader can draw a crisp ~1.6 m tread from a 2 m/pixel map). 1.0 = far / none.
seg_d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; sd = np.arange(0, seg_d[-1], 0.25)
Pd = np.c_[np.interp(sd, seg_d, P[:, 0]), np.interp(sd, seg_d, P[:, 1])]
if bridge:
    keep = np.abs(sd - seg_d[bridge["trail_s"]]) > 7
    Pd = Pd[keep]
tdist, _ = cKDTree(Pd).query(cells, distance_upper_bound=16.0); tdist = np.minimum(tdist.reshape(N, N), 16.0)
trail_df = tdist / 16.0
grades = np.abs(np.diff(prof[::30])) / 30.0
# overlook clearing: flatten a 32 m disc
do = np.hypot(Xw - OVER[0], Zw - OVER[1]); ov = np.clip(1 - (do - 13) / 10, 0, 1)
oy = prof[-1]; h = h * (1 - ov) + oy * ov
# ---------------- 8. masks ----------------
gy, gx = np.gradient(h, SP); slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
north = np.clip(-gy / (np.hypot(gx, gy) + 1e-6), -1, 1)    # +z is south; dh/dz < 0 = slope faces north... (approx aspect term)
moist = np.clip((acc_full - 2.0) / 5.0, 0, 1) * 0.7 + np.clip(1 - dch / 25, 0, 1) * 0.8 + 0.25 * (north * 0.5 + 0.5)
moist = np.clip(ndi.gaussian_filter(moist, 2) + wet * 1.0, 0, 1)
road_m = road_core * np.clip(1 - np.abs(Zw - PAD_C[1]) / 2000, 0, 1)
town_m = np.clip(rrect(PAD_C[0], PAD_C[1], PAD_HALF[0], PAD_HALF[1], 40, 14) * 1.1 - road_core, 0, 1)   # gravel stops ~14 m past the pad edge
masks = np.stack([road_m, town_m, trail_df, np.clip(wet * 1.4, 0, 1)], -1)
os.makedirs(OUT_T, exist_ok=True); os.makedirs(OUT_D, exist_ok=True)
Image.fromarray((masks * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT_T, "terrain_masks.png"))
Image.fromarray((moist * 255).astype(np.uint8), "L").save(os.path.join(OUT_T, "terrain_moisture.png"))
# ---------------- 9. heightmap export ----------------
y = h - pad_h                                   # the town pad sits at y = 0
ymin, ymax = float(y.min()), float(y.max())
q = np.round((y - ymin) / (ymax - ymin) * 65535).astype("<u2")
q.tofile(os.path.join(OUT_T, "valley_heightmap.r16"))
np.save(os.path.join(OUT_D, "_height_f32.npy"), y.astype(np.float32))
meta = {"format": "r16, unsigned 16-bit little-endian, row-major; row 0 = min_z (north), col 0 = min_x (west)",
        "width": N, "height": N, "min_x": MIN_XW, "max_x": MIN_XW + SIZE, "min_z": MIN_ZW, "max_z": MIN_ZW + SIZE,
        "spacing_m": SP, "min_elevation_m": ymin, "max_elevation_m": ymax,
        "decode": "y = min_elevation_m + v / 65535 * (max_elevation_m - min_elevation_m); x = min_x + col * spacing_m; z = min_z + row * spacing_m",
        "town_pad": {"centre_xz": list(PAD_C), "half_extent_xz": list(PAD_HALF), "y": 0.0},
        "axes": "metres, +x east, +z south, +y up", "source": "USGS 3DEP 1/3 arc-second (public domain), Issaquah WA box; compressed and re-graded by Graphy 2 (ours)",
        "compression": {"true_scale_band_m": [2 * KEEP_X, 2 * KEEP_Z], "source_extent_m": [SRC_X, SRC_Z], "height_scale_above_floor": 0.45, "floor_ref_m": FLOOR}}
json.dump(meta, open(os.path.join(OUT_T, "heightmap_meta.json"), "w"), indent=1)
# ---------------- 10. features + stats ----------------
trail_pts = [[round(float(x), 2), round(float(yy - pad_h), 2), round(float(z), 2)] for (x, z), yy in zip(P[::2], prof[::2])]
lamps = []
for zz in np.arange(PAD_C[1] - PAD_HALF[1] + 10, PAD_C[1] + PAD_HALF[1] + 120, 30):
    r = int(np.clip(round((zz - MIN_ZW) / SP), 0, N - 1)); lamps.append([round(float(road_x[r] + 8.5), 2), round(float(road_y[r] - pad_h), 2), round(float(zz), 2)])
feat = {"trail": {"points_xyz": trail_pts, "length_m": float(S[-1]), "median_grade_pct_30m": float(np.median(grades) * 100),
                  "p90_grade_pct_30m": float(np.percentile(grades, 90) * 100), "max_grade_pct_30m": float(grades.max() * 100),
                  "climb_m": float(prof[-1] - prof[0])},
        "trailhead": {"x": TH[0], "y": float(sample(h, *TH) - pad_h), "z": TH[1], "rot_y": float(math.degrees(math.atan2(P[5, 0] - P[0, 0], P[5, 1] - P[0, 1])))},
        "overlook": {"x": OVER[0], "y": float(oy - pad_h), "z": OVER[1], "radius_m": 18, "view_to": [PAD_C[0], 0, PAD_C[1]]},
        "bridge": ({**bridge, "y": bridge["y"] - pad_h} if bridge else None),
        "creeks": CREEK_LINES, "creek_acc_threshold": T_CH, "creek_acc_max": float(acc.max()),
        "wetland": {"x": WET_C[0], "z": WET_C[1], "water_y": WATER_Y - pad_h + 0.45, "radius_m": 140},
        "road": {"points_xyz": [[round(float(road_x[r]), 2), round(float(road_y[r] - pad_h), 2), round(float(road_z[r] + SHIFT_Z), 2)] for r in range(0, N, 8)], "width_m": 12},
        "creek_mask_note": "creek channels = flow accumulation > 2200 cells at 4 m, traced to smoothed polylines (carved 1.2-4.4 m)",
        "lamps": lamps}
json.dump(feat, open(os.path.join(OUT_D, "features.json"), "w"), indent=1)
# preview: hillshade + masks
ls = np.clip(0.5 + (gx * -0.7 + gy * -0.7) * 1.5, 0, 1)
img = np.stack([ls] * 3, -1) * 0.85
img[..., 1] += 0.15 * np.clip(1 - (slope_deg / 40), 0, 1) * (1 - pad)
img = img * (1 - masks[..., 1:2] * 0.5) + masks[..., 1:2] * 0.5 * np.array([0.8, 0.75, 0.6])
img = img * (1 - road_m[..., None]) + road_m[..., None] * 0.2
img = img * (1 - trail_mask[..., None]) + trail_mask[..., None] * np.array([1.0, 0.8, 0.25])
img = img * (1 - wet[..., None] * 0.7) + wet[..., None] * 0.7 * np.array([0.2, 0.35, 0.5])
img = img * (1 - chan_full[..., None] * 0.6) + chan_full[..., None] * 0.6 * np.array([0.2, 0.4, 0.8])
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT_D, "terrain_preview_topdown.png"))
print("PAD", PAD_C, "pad_h(src)", round(pad_h, 1), "Y range", round(ymin, 1), round(ymax, 1))
print("TRAIL length", round(S[-1]), "m climb", round(prof[-1] - prof[0], 1), "median %", round(np.median(grades) * 100, 1), "p90 %", round(np.percentile(grades, 90) * 100, 1), "max %", round(grades.max() * 100, 1))
print("OVERLOOK", OVER, "BRIDGE", bridge, "WETLAND", WET_C, "lamps", len(lamps))
