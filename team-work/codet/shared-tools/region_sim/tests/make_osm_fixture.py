#!/usr/bin/env python3
"""Trim the real OSM cache (data/osm_us101) down to a small offline fixture for the tests.

Keeps route windows (km along US 101 from Port Angeles) and every cached way/node within RADIUS metres of them.
The windows are joined into one route, so stations across the join are artificial -- fine for tests, not for science.

  python3 tests/make_osm_fixture.py [--windows 0-16,60-80] [--out tests/fixtures/osm_mini]
Needs the full cache (run `region-sim corridor fetch` first).  Data (c) OpenStreetMap contributors, ODbL.
"""
import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from region_sim import corridor as K  # noqa: E402

RADIUS = 3500.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(os.path.dirname(HERE), "data", "osm_us101"))
    ap.add_argument("--out", default=os.path.join(HERE, "fixtures", "osm_mini"))
    ap.add_argument("--windows", default="0-14,70-86", help="km windows along the route, comma separated")
    a = ap.parse_args()
    C = K.Corpus(a.src)
    wins = [tuple(float(x) * 1000 for x in w.split("-")) for w in a.windows.split(",")]
    keep_idx = [i for i, s in enumerate(C.station) if any(lo <= s <= hi for lo, hi in wins)]
    pts = [C.route_ll[i] for i in keep_idx]
    kept_xy = [C.route[i] for i in keep_idx]
    # grid hash for fast "near the kept route" test
    cell = 500.0
    grid = {}
    for x, y in kept_xy:
        grid.setdefault((int(x // cell), int(y // cell)), []).append((x, y))

    def near(x, y):
        cx, cy = int(x // cell), int(y // cell)
        r2 = RADIUS * RADIUS
        for gx in range(cx - 8, cx + 9):
            for gy in range(cy - 8, cy + 9):
                for px, py in grid.get((gx, gy), ()):
                    if (px - x) ** 2 + (py - y) ** 2 <= r2:
                        return True
        return False

    def keep_way(el):
        g = el.get("geometry") or []
        return any(near(*K.proj(p["lat"], p["lon"])) for p in g)

    os.makedirs(a.out, exist_ok=True)
    for f in glob.glob(os.path.join(a.out, "*")):
        os.remove(f)
    json.dump({"points": pts, "note": "trimmed fixture route"}, open(os.path.join(a.out, "route_us101.json"), "w"))
    n = 0
    for f in sorted(glob.glob(os.path.join(a.src, "hwy_*.json"))):
        d = json.load(open(f))
        els = [e for e in d["elements"] if e.get("type") == "way" and keep_way(e)]
        n += len(els)
        # drop the per-point node arrays we do not use
        for e in els:
            e.pop("nodes", None)
            e.pop("bounds", None)
        json.dump({"elements": els}, open(os.path.join(a.out, os.path.basename(f).split("_")[0] + "_"
                                                         + os.path.basename(f).split("_")[1] + ".json"), "w"),
                  separators=(",", ":"))
    ex = []
    for f in sorted(glob.glob(os.path.join(a.src, "extra_*.json"))):
        for e in json.load(open(f))["elements"]:
            c = e.get("center") or ({"lat": e.get("lat"), "lon": e.get("lon")} if e.get("lat") else None)
            if c and c["lat"] is not None and near(*K.proj(c["lat"], c["lon"])):
                e.pop("nodes", None)
                e.pop("bounds", None)
                ex.append(e)
            elif e.get("geometry") and keep_way(e):
                e.pop("nodes", None)
                ex.append(e)
    json.dump({"elements": ex}, open(os.path.join(a.out, "extra_00.json"), "w"), separators=(",", ":"))
    open(os.path.join(a.out, "LICENSE_OSM.md"), "w").write(
        "Test fixture: a trimmed extract of OpenStreetMap data.\n\n(c) OpenStreetMap contributors, "
        "Open Database License (ODbL) 1.0 -- https://www.openstreetmap.org/copyright\n\n"
        "Used only to exercise the analysis code offline; it is not shipped in any game build.\n")
    size = sum(os.path.getsize(f) for f in glob.glob(os.path.join(a.out, "*")))
    print(f"fixture: {len(pts)} route points, {n} ways, {len(ex)} extras, {size / 1e6:.2f} MB -> {a.out}")


if __name__ == "__main__":
    main()
