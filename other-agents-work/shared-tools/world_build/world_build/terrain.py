"""Heightmap Y-sampling: bilinear lookups in a 16-bit unsigned little-endian .r16 grid.

Built for Graphy 2's World Graphics Kit (`terrain/valley_heightmap.r16` + `heightmap_meta.json`) but
works with any r16 plus a meta file that gives the grid size, world bounds and elevation range.

Meta format (the kit's, flat keys):
    width, height              grid samples (columns, rows)
    min_x, max_x, min_z, max_z world metres of the first/last sample centre (+x east, +z south)
    spacing_m                  metres between samples (optional if bounds + size give it)
    min_elevation_m, max_elevation_m   y = min + v / 65535 * (max - min)
    town_pad (optional)        {"centre_xz": [x, z], "half_extent_xz": [hx, hz], "y": 0.0}
Row 0 = min_z (north), column 0 = min_x (west), row-major, little-endian u16.
A nested form {"x": [min, max], "z": [min, max], "y": [min, max], "size": [w, h]} is accepted too.

Inside the town pad rectangle a sample within `pad_tolerance_m` (meta, default 0.02 m) of the pad's flat y
returns that y *exactly* (default 0.0): 16-bit quantisation (about 4 mm for a 273 m range) would otherwise
leave +-2 mm noise on the flat pad. Where the terrain really leaves the pad plane inside the rectangle (the
kit's road ramp and creek fringe near the pad edges) the true bilinear height is returned, so props sit on
the actual ground. Outside the grid the point is clamped to the nearest edge sample; `strict=True` raises BadInput.
"""
import array
import json
import math
import os
import sys

from .errors import BadInput

META_NAME = "heightmap_meta.json"


def _num(meta, key, alts=()):
    for k in (key,) + tuple(alts):
        if k in meta:
            v = meta[k]
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise BadInput(f"heightmap meta {k!r} must be a finite number, got {v!r}")
            return float(v)
    raise BadInput(f"heightmap meta is missing {key!r}")


def normalize_meta(meta):
    """Return {width,height,min_x,max_x,min_z,max_z,spacing,min_y,max_y,pad} from either meta layout."""
    if not isinstance(meta, dict):
        raise BadInput("heightmap meta must be a JSON object")
    m = dict(meta)
    if isinstance(m.get("x"), list) and isinstance(m.get("z"), list) and isinstance(m.get("y"), list):
        for axis in "xz":
            if len(m[axis]) != 2:
                raise BadInput(f"heightmap meta {axis!r} must be [min, max]")
            m["min_" + axis], m["max_" + axis] = m[axis]
        if len(m["y"]) != 2:
            raise BadInput("heightmap meta 'y' must be [min, max]")
        m["min_elevation_m"], m["max_elevation_m"] = m["y"]
        size = m.get("size") or m.get("grid")
        if isinstance(size, list) and len(size) == 2:
            m["width"], m["height"] = size
    w, h = _num(m, "width"), _num(m, "height")
    if w != int(w) or h != int(h) or w < 2 or h < 2:
        raise BadInput(f"heightmap width/height must be integers >= 2, got {w}x{h}")
    out = {"width": int(w), "height": int(h),
           "min_x": _num(m, "min_x"), "max_x": _num(m, "max_x"),
           "min_z": _num(m, "min_z"), "max_z": _num(m, "max_z"),
           "min_y": _num(m, "min_elevation_m", ("min_y",)), "max_y": _num(m, "max_elevation_m", ("max_y",))}
    if out["max_x"] <= out["min_x"] or out["max_z"] <= out["min_z"]:
        raise BadInput("heightmap bounds need max_x > min_x and max_z > min_z")
    if out["max_y"] < out["min_y"]:
        raise BadInput("heightmap max_elevation_m is below min_elevation_m")
    sx = (out["max_x"] - out["min_x"]) / (out["width"] - 1)
    sz = (out["max_z"] - out["min_z"]) / (out["height"] - 1)
    if "spacing_m" in m:
        sp = _num(m, "spacing_m")
        if sp <= 0 or abs(sp - sx) > 1e-6 * max(1.0, sp) or abs(sp - sz) > 1e-6 * max(1.0, sp):
            raise BadInput(f"heightmap spacing_m={sp} disagrees with bounds/size (x spacing {sx:g}, z spacing {sz:g})")
    out["sx"], out["sz"] = sx, sz
    pad = m.get("town_pad")
    out["pad"] = None
    if isinstance(pad, dict):
        try:
            cx, cz = (float(v) for v in pad["centre_xz"])
            hx, hz = (float(v) for v in pad["half_extent_xz"])
            py = float(pad.get("y", 0.0))
        except (KeyError, TypeError, ValueError):
            raise BadInput("heightmap meta town_pad needs centre_xz [x,z], half_extent_xz [hx,hz] and optional y")
        if hx <= 0 or hz <= 0 or not all(math.isfinite(v) for v in (cx, cz, hx, hz, py)):
            raise BadInput("heightmap meta town_pad extents must be positive finite numbers")
        tol = pad.get("pad_tolerance_m", m.get("pad_tolerance_m", 0.02))
        if isinstance(tol, bool) or not isinstance(tol, (int, float)) or not 0 <= tol < 1:
            raise BadInput("heightmap meta pad_tolerance_m must be a number in [0, 1)")
        out["pad"] = {"x0": cx - hx, "x1": cx + hx, "z0": cz - hz, "z1": cz + hz, "y": py, "tolerance": float(tol)}
    return out


class Heightmap:
    """Bilinear sampler. Instances are cheap to query (pure Python, no numpy)."""

    def __init__(self, r16_path, meta, data=None):
        self.path = r16_path
        self.meta = normalize_meta(meta)
        m = self.meta
        n = m["width"] * m["height"]
        if data is None:
            try:
                with open(r16_path, "rb") as f:
                    raw = f.read()
            except OSError as e:
                raise BadInput(f"cannot read heightmap {r16_path!r}: {e}")
        else:
            raw = data
        if len(raw) != n * 2:
            raise BadInput(f"heightmap {r16_path!r} is {len(raw)} bytes; a {m['width']}x{m['height']} r16 must be {n * 2}")
        arr = array.array("H")
        arr.frombytes(raw)
        if sys.byteorder == "big":
            arr.byteswap()
        self._v = arr
        self._k = (m["max_y"] - m["min_y"]) / 65535.0
        self.oob_count = 0

    # ---- loading -----------------------------------------------------------------------------
    @classmethod
    def load(cls, r16_path, meta_path=None):
        """Load an .r16 with its meta (explicit path, else heightmap_meta.json beside the .r16)."""
        r16_path = os.fspath(r16_path)
        if not os.path.isfile(r16_path):
            raise BadInput(f"heightmap {r16_path!r} not found")
        if meta_path is None:
            meta_path = os.path.join(os.path.dirname(os.path.abspath(r16_path)), META_NAME)
            if not os.path.isfile(meta_path):
                raise BadInput(f"no heightmap meta given and {meta_path} does not exist; pass --heightmap-meta")
        try:
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
        except OSError as e:
            raise BadInput(f"cannot read heightmap meta {meta_path!r}: {e}")
        except json.JSONDecodeError as e:
            raise BadInput(f"heightmap meta {meta_path!r} is not valid JSON: {e}")
        hm = cls(r16_path, meta)
        hm.meta_path = meta_path
        return hm

    # ---- queries -----------------------------------------------------------------------------
    def in_bounds(self, x, z):
        m = self.meta
        return m["min_x"] <= x <= m["max_x"] and m["min_z"] <= z <= m["max_z"]

    def in_pad(self, x, z):
        p = self.meta["pad"]
        return bool(p) and p["x0"] <= x <= p["x1"] and p["z0"] <= z <= p["z1"]

    def raw_height_at(self, x, z, strict=False):
        """Pure bilinear terrain height (no pad override)."""
        m = self.meta
        if not (math.isfinite(x) and math.isfinite(z)):
            raise BadInput(f"cannot sample the heightmap at ({x}, {z})")
        if not self.in_bounds(x, z):
            if strict:
                raise BadInput(f"point ({x:g}, {z:g}) is outside the heightmap bounds "
                               f"x {m['min_x']:g}..{m['max_x']:g}, z {m['min_z']:g}..{m['max_z']:g}")
            self.oob_count += 1
        w, h = m["width"], m["height"]
        fx = min(max((x - m["min_x"]) / m["sx"], 0.0), w - 1.0)
        fz = min(max((z - m["min_z"]) / m["sz"], 0.0), h - 1.0)
        ix, iz = min(int(fx), w - 2), min(int(fz), h - 2)
        tx, tz = fx - ix, fz - iz
        v, i = self._v, iz * w + ix
        a = v[i] + (v[i + 1] - v[i]) * tx
        b = v[i + w] + (v[i + w + 1] - v[i + w]) * tx
        return m["min_y"] + (a + (b - a) * tz) * self._k

    def height_at(self, x, z, strict=False):
        """Terrain y at world (x, z); exactly the pad's flat y on the flat part of the town pad."""
        raw = self.raw_height_at(x, z, strict)
        if self.in_pad(x, z):
            pad = self.meta["pad"]
            if abs(raw - pad["y"]) <= pad["tolerance"]:
                return pad["y"]
        return raw

    def describe(self):
        m = self.meta
        return {"path": os.path.abspath(self.path), "grid": [m["width"], m["height"]],
                "x": [m["min_x"], m["max_x"]], "z": [m["min_z"], m["max_z"]], "y": [m["min_y"], m["max_y"]],
                "spacing_m": m["sx"], "town_pad": m["pad"]}
