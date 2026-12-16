"""Charts and maps of the analysed US 101 corridor (needs matplotlib; research output only, not used by the generator).
Every image carries the OpenStreetMap attribution. (c) OpenStreetMap contributors, ODbL 1.0."""
import json
import math
import os

from . import corridor as K
from .errors import EnvError

ATTR = "(c) OpenStreetMap contributors, ODbL 1.0 - used as a statistical reference"
CLS_STYLE = {"us101": ("#d1342b", 1.9), "trunk": ("#d1342b", 1.6), "primary": ("#e58a2f", 1.2), "secondary": ("#e0b030", 1.0),
             "tertiary": ("#7a9a3a", 0.8), "unclassified": ("#4f8f8f", 0.6), "residential": ("#555555", 0.5),
             "service": ("#8a6bb0", 0.4), "driveway": ("#b5a0cc", 0.3), "track": ("#8a5a2a", 0.5), "living_street": ("#555555", 0.5),
             "link": ("#d1342b", 0.9)}
ORDER = ["driveway", "service", "residential", "living_street", "unclassified", "track", "tertiary", "secondary", "primary",
         "link", "trunk", "us101"]


def _mpl():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError as e:
        raise EnvError("matplotlib is needed for corridor reports (pip install matplotlib): " + str(e))


def _segments(G, ways, xlim=None, ylim=None, cls_filter=None):
    out = {}
    for wid, el in ways.items():
        c = K.way_class(el.get("tags", {}))
        if not c or c == "parking" or (cls_filter and c not in cls_filter):
            continue
        pts = [K.proj(p["lat"], p["lon"]) for p in el["geometry"]]
        if xlim:
            if max(p[0] for p in pts) < xlim[0] or min(p[0] for p in pts) > xlim[1] or \
               max(p[1] for p in pts) < ylim[0] or min(p[1] for p in pts) > ylim[1]:
                continue
        out.setdefault(c, []).append(pts)
    return out


def _draw(ax, segs, scale=1.0):
    from matplotlib.collections import LineCollection
    for c in ORDER:
        if c in segs:
            col, w = CLS_STYLE.get(c, ("#666", 0.5))
            ax.add_collection(LineCollection([[(x / 1000.0, y / 1000.0) for x, y in s] for s in segs[c]],
                                             colors=col, linewidths=w * scale, capstyle="round"))


def corridor_map(C, stats, out):
    plt = _mpl()
    ways = dict(C.ways)
    ways.update(C.spur_ways)
    segs = _segments(None, ways)
    fig, ax = plt.subplots(figsize=(10, 13), dpi=110)
    _draw(ax, segs, 1.0)
    rt = [(x / 1000.0, y / 1000.0) for x, y in C.route]
    ax.plot([p[0] for p in rt], [p[1] for p in rt], color="#d1342b", lw=1.6, alpha=0.9)
    for n, t in stats["towns"].items():
        x, y = K.proj(t["lat"], t["lon"])
        ax.plot([x / 1000.0], [y / 1000.0], "o", color="#10243a", ms=4)
        ax.annotate(n, (x / 1000.0, y / 1000.0), xytext=(5, 4), textcoords="offset points", fontsize=8,
                    color="#10243a", weight="bold")
    ax.set_aspect("equal")
    ax.autoscale()
    ax.set_xlabel("east (km)")
    ax.set_ylabel("north (km)")
    ax.set_title("US 101 corridor, Port Angeles to Hoquiam: every road within ~4 km (and the SR 112/110/113 spurs)")
    handles = [plt.Line2D([0], [0], color=CLS_STYLE[c][0], lw=2) for c in ("us101", "tertiary", "unclassified", "residential",
                                                                         "service", "track")]
    ax.legend(handles, ["US 101", "tertiary", "unclassified", "residential", "service", "track"], loc="lower left", fontsize=8)
    fig.text(0.01, 0.005, ATTR, fontsize=7, color="#444")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def town_closeups(C, stats, out, names=("Port Angeles", "Forks", "Amanda Park", "Hoquiam")):
    plt = _mpl()
    ways = dict(C.ways)
    ways.update(C.spur_ways)
    fig, axs = plt.subplots(2, 2, figsize=(11, 11), dpi=110)
    for ax, n in zip(axs.flat, names):
        t = stats["towns"].get(n)
        tm = stats["towns_metrics"].get(n, {})
        if not t:
            continue
        cx, cy = K.proj(t["lat"], t["lon"])
        r = max(1500.0, (t["radius_m"] or 1000.0) * 1.15)
        segs = _segments(None, ways, (cx - r, cx + r), (cy - r, cy + r))
        _draw(ax, segs, 1.5)
        rt = [(x / 1000.0, y / 1000.0) for x, y in C.route if abs(x - cx) < r and abs(y - cy) < r]
        if rt:
            ax.plot([p[0] for p in rt], [p[1] for p in rt], color="#d1342b", lw=2.4)
        circ = plt.Circle((cx / 1000.0, cy / 1000.0), (t["radius_m"] or 1000.0) / 1000.0, fill=False, ls="--", color="#2060c0", lw=0.8)
        ax.add_patch(circ)
        ax.set_xlim((cx - r) / 1000.0, (cx + r) / 1000.0)
        ax.set_ylim((cy - r) / 1000.0, (cy + r) / 1000.0)
        ax.set_aspect("equal")
        ax.set_title(f"{n}  ({t['archetype'].replace('_', ' ')})\nblock {((tm.get('block_len_m') or {}).get('p50') or 0):.0f} m, "
                     f"T {tm.get('t_junction_share', 0):.0%}, dead ends {tm.get('dead_end_share', 0):.0%}, "
                     f"grid {tm.get('grid_alignment', 0):.2f}", fontsize=9)
        ax.tick_params(labelsize=6)
    fig.text(0.01, 0.005, ATTR + "   (red = US 101, dashed = analysis radius)", fontsize=7, color="#444")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def spacing_charts(C, stats, out):
    plt = _mpl()
    fig, axs = plt.subplots(2, 1, figsize=(11, 8), dpi=110, gridspec_kw={"height_ratios": [1.1, 1]})
    ax = axs[0]
    L = C.length_m / 1000.0
    for n, t in stats["towns"].items():
        if t.get("spur") or t.get("s0") is None:
            continue
    towns = [(n, t) for n, t in stats["towns"].items() if not t["spur"] and t["station_m"] is not None]
    for n, t in towns:
        s0 = max(0.0, (t["station_m"] - t["radius_m"]) / 1000.0)
        s1 = min(L, (t["station_m"] + t["radius_m"]) / 1000.0)
        ax.axvspan(s0, s1, color="#cfe3ff", alpha=0.8)
        ax.text((s0 + s1) / 2, 6.6, n, rotation=90, fontsize=7, va="top", ha="center")
    colors = {"driveway": "#b5a0cc", "farm_lane": "#d5a64a", "logging_spur": "#8a5a2a", "trailhead_road": "#3a9a4a",
              "resort_lane": "#2aa8c8", "connector": "#e0602a", "subdivision": "#777"}
    ys = {k: i for i, k in enumerate(colors)}
    for a in stats["attachments_sample"]:
        ax.plot([a["station_m"] / 1000.0], [ys.get(a["kind"], 0)], "|", color=colors.get(a["kind"], "k"), ms=11, mew=1.1)
    ax.set_yticks(list(ys.values()))
    ax.set_yticklabels(list(ys.keys()), fontsize=8)
    ax.set_xlim(0, L)
    ax.set_ylim(-0.7, 7.2)
    ax.set_xlabel("distance along US 101 from Port Angeles (km)")
    ax.set_title("Side roads leaving US 101 outside the towns, by kind (blue bands = towns)")
    ax = axs[1]
    for key, col, lab in (("open", "#2060c0", "open road"), ("approach", "#e0602a", "town approach")):
        q = stats["junction_spacing_open_km"][key]
        vals = [q.get(k) for k in ("p10", "p25", "p50", "p75", "p90")]
        if None in vals:
            continue
        ax.plot([v * 1000.0 for v in vals], [10, 25, 50, 75, 90], "o-", color=col, label=lab)
    ax.set_xscale("log")
    ax.set_xlabel("gap between side roads (m, log scale)")
    ax.set_ylabel("percentile")
    ax.grid(alpha=0.3)
    ax.legend()
    ax.set_title("Gap between side roads along the highway (any side road, driveways included)")
    fig.text(0.01, 0.005, ATTR, fontsize=7, color="#444")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def kind_charts(stats, out):
    plt = _mpl()
    bk = stats["branch_kinds"]
    kinds = sorted(bk, key=lambda k: -bk[k]["count"])
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), dpi=110)
    axs[0].barh(kinds, [bk[k]["share"] * 100 for k in kinds], color="#4f7fb0")
    axs[0].invert_yaxis()
    axs[0].set_title("Share of side roads (%)")
    for k_i, k in enumerate(kinds):
        q = bk[k]["total_len_m"]
        if q.get("p50") is None:
            continue
        axs[1].plot([q["p25"], q["p75"]], [k_i, k_i], "-", color="#8a5a2a", lw=5, solid_capstyle="butt")
        axs[1].plot([q["p50"]], [k_i], "wo", mec="k")
    axs[1].set_yticks(range(len(kinds)))
    axs[1].set_yticklabels(kinds)
    axs[1].invert_yaxis()
    axs[1].set_xscale("log")
    axs[1].set_title("Length of the road network behind one junction\n(median dot, 25-75% bar, m)")
    de = [bk[k]["dead_end_share"] * 100 for k in kinds]
    lp = [bk[k]["loop_share"] * 100 for k in kinds]
    axs[2].barh(kinds, de, color="#c0504d", label="dead end")
    axs[2].barh(kinds, lp, left=de, color="#4f81bd", label="loops back")
    axs[2].invert_yaxis()
    axs[2].set_title("Dead ends vs loops (%)")
    axs[2].legend(fontsize=8)
    fig.text(0.01, 0.005, ATTR, fontsize=7, color="#444")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def town_chart(stats, out):
    plt = _mpl()
    tm = {n: m for n, m in stats["towns_metrics"].items() if not m.get("empty")}
    names = sorted(tm, key=lambda n: -tm[n]["junctions_per_km2"])
    fig, axs = plt.subplots(1, 4, figsize=(14, 4.2), dpi=110)
    for ax, key, title, scale in ((axs[0], "junctions_per_km2", "junctions per km2", 1), (axs[1], "dead_end_share", "dead-end share", 1),
                                   (axs[2], "grid_alignment", "grid alignment (0-1)", 1), (axs[3], "t_junction_share", "T-junction share", 1)):
        ax.barh(names, [tm[n][key] * scale for n in names], color="#4f7fb0")
        ax.invert_yaxis()
        ax.set_title(title, fontsize=10)
        if ax is not axs[0]:
            ax.set_yticklabels([])
    fig.text(0.01, 0.005, ATTR, fontsize=7, color="#444")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def make_all(data_dir, stats, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    C = K.Corpus(data_dir)
    files = {}
    for name, fn in (("us101_corridor_map.png", lambda p: corridor_map(C, stats, p)),
                     ("us101_town_closeups.png", lambda p: town_closeups(C, stats, p)),
                     ("us101_side_road_spacing.png", lambda p: spacing_charts(C, stats, p)),
                     ("us101_side_road_kinds.png", lambda p: kind_charts(stats, p)),
                     ("us101_town_patterns.png", lambda p: town_chart(stats, p))):
        p = os.path.join(out_dir, name)
        fn(p)
        files[name] = p
    return files
