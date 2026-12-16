"""Render Harbor End (PA-inspired) game maps + real-vs-game overlay. Graphy 2, Dec 11 2026. Run: python3 render_maps.py"""
import json, math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, Polygon, FancyArrowPatch
from matplotlib.colors import LightSource, LinearSegmentedColormap
from matplotlib.path import Path
import pa_layout as L

KIT = "../../world_kit"
meta = json.load(open(f"{KIT}/terrain/heightmap_meta.json"))
H0 = np.load(f"{KIT}/data/_height_f32.npy").astype(np.float32)
dm = json.load(open(f"{KIT}/districts/district_map.json"))
feat = json.load(open(f"{KIT}/data/features.json"))
X0, X1, Z0, Z1 = meta["min_x"], meta["max_x"], meta["min_z"], meta["max_z"]
xs = np.linspace(X0, X1, H0.shape[1]); zs = np.linspace(Z0, Z1, H0.shape[0]); XX, ZZ = np.meshgrid(xs, zs)

def seg_dist(px, pz, pts):
    d = np.full(px.shape, 1e9, np.float32)
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        vx, vz = bx-ax, bz-az; t = np.clip(((px-ax)*vx+(pz-az)*vz)/(vx*vx+vz*vz), 0, 1)
        d = np.minimum(d, np.hypot(px-(ax+t*vx), pz-(az+t*vz)))
    return d

def variant_terrain(v):
    """Proposed terrain edit (concept only). Returns (height, sea_mask)."""
    h = H0.copy(); c = v["carve"]
    if c["kind"] == "bay":
        # bay: carve below sea where ground is low (< 12 m) so hills stay as natural bluffs; west shore bends north (mill flats stay dry)
        sx = np.where(XX < -300, c["shore_z"] - ((-300-XX)/260.0)**2*260, c["shore_z"])
        spz = np.interp(XX, [p[0] for p in c["spit"]], [p[1] for p in c["spit"]])
        inside = (ZZ < sx) & (XX > c["x0"]) & (XX < c["x1"]) & (H0 < 22) & ((ZZ > spz) | (XX > c["spit"][-1][0]))
        edge = np.minimum(sx-ZZ, 22-H0); w = np.clip(edge/30.0, 0, 1)
        target = L.SEA_Y - 2 - 8*w
        h = np.where(inside, np.minimum(h, h*(1-w) + target*w), h)
        north = (ZZ < spz) & (XX > c["strait_x"][0]) & (XX < c["strait_x"][1]) & (H0 < 45)
        h = np.where(north, np.minimum(h, L.SEA_Y-7), h)
        sp = seg_dist(XX, ZZ, c["spit"])
        h = np.where(sp < c["spit_w"]/2, np.maximum(h, 1.5 - (sp/(c["spit_w"]/2))**2*2.5), h)
    else:
        shore = c["shore_z"]
        lowN = (ZZ < shore) & (H0 < 4)
        h = np.where(lowN, np.minimum(h, L.SEA_Y - 3 - np.clip((shore-ZZ)/60, 0, 6)), h)
        h = np.where((ZZ >= shore) & (h < 0) , np.maximum(h, -0.5), h)  # fill creek mouths south of the shore (keep creek carve shallow)
        sp = seg_dist(XX, ZZ, c["spit"])
        h = np.where(sp < c["spit_w"]/2, np.maximum(h, 1.5 - (sp/(c["spit_w"]/2))**2*2.5), h)
    sea = h < L.SEA_Y
    if c["kind"] != "bay": sea &= ZZ < c["shore_z"] + 40
    return h, sea

cm_land = LinearSegmentedColormap.from_list("pnw", ["#6f8a5a", "#4f6e44", "#3d5a3a", "#5d6b55", "#8d8f86", "#d9dcd8"])
CAT = {"downtown":"#e9a23b","pier":"#FF3D6B","ferry":"#2f6fb5","nature":"#2e8b57","job":"#c26a2d","college":"#9b2335","route":"#555","cut":"#999","backdrop":"#7a7a9a"}
ACT = {"college":"#9b2335","job":"#c26a2d","hobby":"#e9a23b","skate":"#FF3D6B","nature":"#1f7a4c"}

def draw_base(ax, h, sea, pad=260):
    ls = LightSource(azdeg=315, altdeg=40)
    rgb = ls.shade(np.clip(h, -5, 250), cmap=cm_land, vert_exag=3, blend_mode="soft", dx=2, dy=2, vmin=-5, vmax=220)[..., :3]
    water = np.array([0.33, 0.52, 0.62]); deep = np.array([0.20, 0.36, 0.48])
    depth = np.clip((L.SEA_Y - h)/12, 0, 1)[..., None]
    rgb = np.where(sea[..., None], water*(1-depth) + deep*depth, rgb)
    ax.imshow(rgb, extent=[X0, X1, Z1, Z0], origin="upper", interpolation="bilinear", zorder=0)
    ax.contour(XX[::4, ::4], ZZ[::4, ::4], h[::4, ::4], levels=np.arange(10, 260, 20), colors="k", linewidths=0.25, alpha=0.25, zorder=1)
    ax.set_xlim(X0-pad, X1+pad); ax.set_ylim(Z1+pad, Z0-pad); ax.set_aspect("equal")
    # backdrop ring hint
    ax.add_patch(Rectangle((X0-pad, Z0-pad), X1-X0+2*pad, Z1-Z0+2*pad, fc="#cfd6dc", ec="none", zorder=-1))
    ax.add_patch(Rectangle((X0, Z0), X1-X0, Z1-Z0, fc="none", ec="k", lw=1.6, zorder=6))
    tx = L.TEST_BOX
    ax.add_patch(Rectangle((tx[0], tx[2]), tx[1]-tx[0], tx[3]-tx[2], fc="#ffffff", ec="#d00", hatch="////", lw=1.2, alpha=0.85, zorder=7))
    ax.text(tx[0]+60, tx[2]+40, "Codet\ntest box\n(clear)", fontsize=5.5, ha="center", va="center", color="#a00", zorder=8, weight="bold")
    # scale bar
    sx, sz = X0+40, Z1-60
    ax.plot([sx, sx+500], [sz, sz], color="k", lw=3, zorder=9); ax.text(sx+250, sz-22, "500 m (game)", ha="center", fontsize=7, zorder=9)
    ax.annotate("N", xy=(X1-60, Z0+160), xytext=(X1-60, Z0+60), ha="center", fontsize=10, weight="bold",
                arrowprops=dict(arrowstyle="<-", lw=2), zorder=9)

def draw_districts(ax, proposed):
    for d in dm["districts"]:
        s = d["shape"]
        ax.add_patch(Ellipse(s["centre_xz"], 2*s["radii_xz"][0], 2*s["radii_xz"][1], angle=s["rot_deg"], fc="none", ec="#222", ls=(0, (4, 3)), lw=0.8, alpha=0.6, zorder=3))
    for p in proposed:
        s = p["shape"]
        ax.add_patch(Ellipse(s["centre_xz"], 2*s["radii_xz"][0], 2*s["radii_xz"][1], angle=s["rot_deg"], fc=p["_col"]+"22", ec=p["_col"], lw=1.4, zorder=3))
        cx, cz = s["centre_xz"]
        ax.text(cx, cz - s["radii_xz"][1]*0.72, p["name"], fontsize=6.5, ha="center", color="k", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=p["_col"], alpha=0.85, lw=0.6))

def draw_routes(ax, vid):
    styles = {"Strait":("#f2f2f2", "-", 3.2), "Bus":("#2f6fb5", "--", 1.6), "Gale":("#FF3D6B", "-", 2.0), "Spit":("#e8d9a8", "-", 2.4), "Pier":("#e8d9a8", "-", 2.4)}
    for name, pts in L.ROUTES[vid].items():
        col, lsx, lw = next(v for k, v in styles.items() if name.startswith(k))
        a = np.array(pts)
        ax.plot(a[:, 0], a[:, 1], ls=lsx, color=col, lw=lw, zorder=4, solid_capstyle="round", label=name,
                path_effects=None)
    t = np.array(feat["trail"]["points_xyz"]); ax.plot(t[:, 0], t[:, 2], color="#8b5a2b", lw=1.2, ls=":", zorder=4, label="Ravine trail (existing)")
    r = np.array(feat["road"]["points_xyz"])
    r = r[r[:, 2] > (-100 if vid == "A" else -600)]
    ax.plot(r[:, 0], r[:, 2], color="#444", lw=1.4, zorder=4, label="Valley / Flats Rd (existing)")
    fr = [(-95,-240),(150,-520),(330,-760),(700,-1150)] if vid == "A" else [(-160,-700),(100,-900),(500,-1150)]
    a = np.array(fr); ax.plot(a[:,0], a[:,1], color="#2f6fb5", lw=1.2, ls=(0,(1,2)), zorder=4, label="Ferry lane (to Kestrel Isle)")
    ms = L.ROUTES  # main st
    ax.add_patch(Rectangle((-52, 104), 224, 16, fc="#333", ec="none", zorder=4))

def proposed_districts(vid):
    import propose_json as P
    return P.new_districts(vid)

def draw_landmarks(ax, v, table_ax):
    rows = []
    n = 0
    for lm in v["landmarks"]:
        if lm["xz"] is None: rows.append(("–", lm["name"], lm["zone"])); continue
        n += 1; x, z = lm["xz"]
        if lm["zone"] == "backdrop":
            x = np.clip(x, X0-200, X1+200); z = np.clip(z, Z0-200, Z1+200)
        ax.scatter([x], [z], s=95, c=CAT.get(lm["kind"], "#333"), ec="white", lw=1.2, zorder=10)
        ax.text(x, z, str(n), fontsize=6.5, color="white", ha="center", va="center", weight="bold", zorder=11)
        rows.append((str(n), lm["name"], lm["zone"]))
    table_ax.axis("off"); table_ax.set_xlim(0,1); table_ax.set_ylim(0,1)
    y = 1.0
    table_ax.text(0, y, "Landmarks", fontsize=10, weight="bold", va="top"); y -= 0.045
    for k, nm, zone in rows:
        table_ax.text(0, y, f"{k:>2}  {nm}" + ("" if zone == "playable" else f"  [{zone}]"), fontsize=7, va="top"); y -= 0.033
    return y

def draw_activities(ax, vid, table_ax, y):
    i = 0 if vid == "A" else 1
    for lab, cat, a, b in L.ACTIVITIES:
        x, z = (a, b)[i]
        ax.scatter([x], [z], marker="D", s=22, c=ACT[cat], ec="k", lw=0.4, zorder=9)
    y -= 0.02
    table_ax.text(0, y, "Activity markers (diamonds)", fontsize=9, weight="bold", va="top"); y -= 0.04
    for cat, col in ACT.items():
        labs = [l for l, c, *_ in L.ACTIVITIES if c == cat]
        table_ax.scatter([0.02], [y-0.012], marker="D", s=26, c=col, ec="k", lw=0.4, clip_on=False)
        txt = f"{cat}: " + "; ".join(labs)
        import textwrap
        for j, line in enumerate(textwrap.wrap(txt, 62)):
            table_ax.text(0.06, y, line, fontsize=6.3, va="top"); y -= 0.026
        y -= 0.006
    return y

def render_variant(v, out):
    h, sea = variant_terrain(v)
    fig = plt.figure(figsize=(17, 11.2), dpi=130)
    ax = fig.add_axes([0.02, 0.04, 0.62, 0.90]); tab = fig.add_axes([0.655, 0.04, 0.33, 0.90])
    draw_base(ax, h, sea)
    draw_districts(ax, proposed_districts(v["id"]))
    draw_routes(ax, v["id"])
    y = draw_landmarks(ax, v, tab)
    y = draw_activities(ax, v["id"], tab, y)
    ax.legend(loc="lower right", fontsize=6.5, framealpha=0.85)
    ax.text(X0-240, Z0-200, "BACKDROP RING (1 km, not walkable): the strait, Kestrel Isle city lights, ferry wake", fontsize=8, color="#334", weight="bold")
    ax.text(X0-240, Z1+220, "BACKDROP RING: Olympic-style peaks above Gale Ridge (snowcaps, low cloud)", fontsize=8, color="#334", weight="bold")
    ax.set_xticks(range(-800, 1001, 200)); ax.set_yticks(range(-1000, 1001, 200)); ax.tick_params(labelsize=6)
    ax.set_xlabel("x (m, east)", fontsize=7); ax.set_ylabel("z (m, south)", fontsize=7)
    fig.suptitle(f"Harbor End, inspired by Port Angeles  ·  {v['title']}  ·  proposal, Graphy 2, Dec 11 2026", fontsize=12, weight="bold", x=0.5, y=0.985)
    tab.text(0, y-0.01, "Dashed black ellipses = current districts; coloured = proposed.\nWater = proposed sea plane at y = -3 m (terrain edit is a proposal).\nAll names are fictional. Real places are reference only.", fontsize=6.8, va="top", color="#333")
    fig.savefig(out); plt.close(fig); print("wrote", out)

def render_overlay(out):
    ref = json.load(open("osm/pa_ref_local.json"))["classes"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(18, 9.4), dpi=120, gridspec_kw=dict(width_ratios=[1.35, 1]))
    # LEFT: real PA at true scale, with our 2x2 km box (centred so downtown sits on Main St)
    a1.set_facecolor("#efe6cf")
    segs = [list(map(tuple, s)) for s in ref["coast"]]; cur = segs.pop(0)
    while segs:
        for i, s in enumerate(segs):
            if s[0] == cur[-1]: cur += s[1:]; segs.pop(i); break
            if s[-1] == cur[0]: cur = s + cur[1:]; segs.pop(i); break
        else: break
    wp = cur + [(cur[-1][0], -9000), (cur[0][0], -9000)]   # OSM coastline keeps land on the left: close over the water (north)
    a1.add_patch(Polygon(wp, closed=True, fc="#9fc2da", ec="none", zorder=0))
    for pts in ref["building"][::1]:
        p = np.array(pts); a1.fill(p[:, 0], p[:, 1], color="#b9b2a5", lw=0, zorder=2)
    for pts in ref["wood"] + ref["park"]:
        p = np.array(pts); a1.fill(p[:, 0], p[:, 1], color="#9dbb8d", alpha=0.6, lw=0, zorder=1)
    for pts in ref["industrial"]:
        p = np.array(pts); a1.fill(p[:, 0], p[:, 1], color="#c9a98a", alpha=0.7, lw=0, zorder=1)
    for pts in ref["minor"]:
        p = np.array(pts); a1.plot(p[:, 0], p[:, 1], color="#ffffff", lw=0.5, zorder=3)
    for pts in ref["major"]:
        p = np.array(pts); a1.plot(p[:, 0], p[:, 1], color="#f3c44e", lw=1.3, zorder=4)
    for pts in ref["stream"]:
        p = np.array(pts); a1.plot(p[:, 0], p[:, 1], color="#2c6e9e", lw=0.9, zorder=4)
    for pts in ref["coast"]:
        p = np.array(pts); a1.plot(p[:, 0], p[:, 1], color="#1d3f5a", lw=1.4, zorder=5)
    # land tint: fill south of coastline roughly by drawing a big land rectangle under? (coast lines only; water bg)
    a1.set_xlim(-7200, 3600); a1.set_ylim(4200, -3400); a1.set_aspect("equal")
    # game box at true scale, placed so Main St (60,112) sits on real downtown (0,0)
    off = (-60, -112)
    a1.add_patch(Rectangle((L.PLAY[0]+off[0], L.PLAY[2]+off[1]), L.PLAY[1]-L.PLAY[0], L.PLAY[3]-L.PLAY[2], fc="#FF3D6B18", ec="#FF3D6B", lw=2.2, zorder=8))
    a1.text(L.PLAY[0]+off[0]+20, L.PLAY[2]+off[1]-40, "our whole 2x2 km playable map at TRUE scale", color="#c0204a", fontsize=8, weight="bold", zorder=9)
    a1.add_patch(Rectangle((L.PLAY[0]+off[0]-1000, L.PLAY[2]+off[1]-1000), L.PLAY[1]-L.PLAY[0]+2000, L.PLAY[3]-L.PLAY[2]+2000, fc="none", ec="#c0204a", ls="--", lw=1, zorder=8))
    a1.text(L.PLAY[0]+off[0]-980, L.PLAY[3]+off[1]+990, "+1 km backdrop ring", color="#c0204a", fontsize=7, zorder=9, va="bottom")
    for i, (k, r) in enumerate([(k, r) for k, r in L.REAL.items() if k not in ("victoria", "ridge")]):
        x, z = r["xz"]; a1.scatter([x], [z], s=40, c="k", zorder=10)
        a1.text(x+60, z-50, r["name"].split(" (")[0].split(" /")[0], fontsize=6.5, zorder=10, bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.6))
    a1.annotate("Hurricane Ridge: ~29 km by road\n(far off-panel to the south)", xy=(-3000, 4150), xytext=(-6900, 3700), fontsize=7, arrowprops=dict(arrowstyle="->"))
    a1.annotate("Victoria, B.C. 37 km by ferry", xy=(2000, -3380), xytext=(500, -3000), fontsize=7, arrowprops=dict(arrowstyle="->"))
    a1.set_title("REAL Port Angeles (OSM reference, true scale, 1 grid = 1 km)", fontsize=10, weight="bold")
    a1.set_xticks(range(-7000, 3601, 1000)); a1.set_yticks(range(-3000, 4201, 1000)); a1.grid(alpha=0.25); a1.tick_params(labelsize=6)
    # RIGHT: game variant A with arrows real -> game for each landmark (compressed)
    v = L.A; h, sea = variant_terrain(v); draw_base(a2, h, sea, pad=300)
    sc = 0.25
    for lm in v["landmarks"]:
        if lm["xz"] is None or lm["zone"] == "backdrop" or lm["real"] in ("ridge",): continue
        rx, rz = L.REAL[lm["real"]]["xz"]; gx, gz = lm["xz"]
        # where the real spot would land at a flat 1:4 squeeze around Main St
        fx, fz = 60 + rx*sc, 112 + rz*sc
        a2.scatter([fx], [fz], s=18, facecolors="none", ec="k", lw=0.8, zorder=9)
        a2.add_patch(FancyArrowPatch((fx, fz), (gx, gz), arrowstyle="->", mutation_scale=8, color="#222", lw=0.7, zorder=9))
        a2.scatter([gx], [gz], s=40, c=CAT.get(lm["kind"]), ec="white", zorder=10)
        dreal = math.hypot(rx, rz); dg = math.hypot(gx-60, gz-112)
        a2.text(gx+25, gz+5, f"{lm['name'].split(' (')[0]}\n{dreal/1000:.1f} km -> {dg/1000:.2f} km (1:{dreal/max(dg,1):.1f})", fontsize=5.6, zorder=11, bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.5))
    a2.set_title("GAME Harbor End, Variant A (open circle = flat 1:4 squeeze; arrow = where we moved it for play)", fontsize=9, weight="bold")
    a2.tick_params(labelsize=6)
    fig.suptitle("Real vs game: the whole game map fits inside downtown-to-the-college; we keep the shapes, squeeze the gaps", fontsize=12, weight="bold")
    fig.tight_layout(); fig.savefig(out); plt.close(fig); print("wrote", out)

if __name__ == "__main__":
    render_variant(L.A, "pa_game_map.png")
    render_variant(L.B, "pa_game_map_variant_b.png")
    render_overlay("pa_real_vs_game_overlay.png")
