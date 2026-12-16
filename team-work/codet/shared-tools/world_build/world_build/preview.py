"""Top-down PNG preview of a snapshot (pure standard library: zlib + struct, tiny bitmap font).

Draws: zones (fill colours), region grid + seam bands, paths (by kind), entity footprints (by tag),
NPC spawns (dots), region labels with the current lease holder. North is up (+z goes down the image).
"""
import math
import struct
import zlib

from . import checks as C
from . import geometry as G
from .model import BUILTIN_ASSETS

# 3x5 font, rows top->bottom, 3 bits each
FONT = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "Q": "010101101110011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", "0": "111101101101111", "1": "010110010010111",
    "2": "110001010100111", "3": "110001010001110", "4": "101101111001001", "5": "111100110001110",
    "6": "011100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001110",
    "_": "000000000000111", "-": "000000111000000", ".": "000000000000010", ":": "000010000010000",
    " ": "000000000000000", "/": "001001010100100", "(": "010100100100010", ")": "010001001001010",
    "=": "000111000111000", "+": "000010111010000", "#": "101111101111101", "@": "010101111100011",
}

PATH_COLORS = {"road": (70, 70, 80), "street": (85, 85, 95), "footpath": (225, 205, 160), "rail": (255, 61, 107),
               "bus": (255, 204, 64), "skate_line": (255, 61, 107)}
TAG_COLORS = [("building", (216, 207, 196)), ("shop", (246, 163, 122)), ("house", (255, 217, 230)),
              ("gull", (236, 236, 236)), ("tree", (63, 143, 58)), ("nature", (63, 143, 58)), ("lamp", (255, 204, 64)),
              ("skate", (255, 61, 107)), ("prop", (176, 125, 72)), ("street", (154, 167, 184))]


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Canvas:
    def __init__(self, w, h, bg=(24, 26, 32)):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c, alpha=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(c)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - alpha) + c[k] * alpha)

    def rect(self, x0, y0, x1, y1, c, alpha=1.0):
        for y in range(max(0, int(y0)), min(self.h, int(math.ceil(y1)))):
            for x in range(max(0, int(x0)), min(self.w, int(math.ceil(x1)))):
                self.set(x, y, c, alpha)

    def polygon(self, pts, c, alpha=1.0):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(math.ceil(max(ys))) + 1)):
            for x in range(max(0, int(min(xs))), min(self.w, int(math.ceil(max(xs))) + 1)):
                if G.point_in_polygon((x + 0.5, y + 0.5), pts):
                    self.set(x, y, c, alpha)

    def outline(self, pts, c):
        for i in range(len(pts)):
            self.line(pts[i], pts[(i + 1) % len(pts)], c, 1)

    def line(self, a, b, c, width=1.0, alpha=1.0):
        x0, y0 = a
        x1, y1 = b
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        r = max(0.5, width / 2)
        ri = int(math.ceil(r))
        done = set()
        for i in range(n + 1):
            t = i / n
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for dy in range(-ri, ri + 1):
                for dx in range(-ri, ri + 1):
                    if dx * dx + dy * dy <= r * r:
                        p = (int(cx + dx), int(cy + dy))
                        if p not in done:
                            done.add(p)
                            self.set(p[0], p[1], c, alpha)

    def circle(self, cx, cy, r, c):
        for dy in range(-int(r) - 1, int(r) + 2):
            for dx in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r:
                    self.set(int(cx + dx), int(cy + dy), c)

    def text(self, x, y, s, c, scale=2, shadow=(0, 0, 0)):
        for pass_c, off in ((shadow, 1), (c, 0)):
            if pass_c is None:
                continue
            cx = x
            for ch in s.upper():
                g = FONT.get(ch, FONT[" "])
                for row in range(5):
                    for col in range(3):
                        if g[row * 3 + col] == "1":
                            self.rect(cx + col * scale + off, y + row * scale + off,
                                      cx + (col + 1) * scale + off, y + (row + 1) * scale + off, pass_c)
                cx += 4 * scale

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * self.w * 3:(y + 1) * self.w * 3]) for y in range(self.h))

        def chunk(t, d):
            return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)) +
                chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def _entity_color(e):
    if e["asset"] in BUILTIN_ASSETS:
        base = hex_rgb(BUILTIN_ASSETS[e["asset"]]["color"])
    else:
        base = (176, 125, 72)
    for tag, col in TAG_COLORS:
        if tag in e["tags"]:
            return col
    return base


def render(snap, cfg, out_path, px_per_m=None, holders=None, title=None, max_px=2400):
    X0, Z0, X1, Z1 = cfg.world_bounds()
    W, H = X1 - X0, Z1 - Z0
    if px_per_m is None:
        px_per_m = max(1.0, min(8.0, max_px / max(W, H)))
    if max(W, H) * px_per_m > 8000:
        raise ValueError("preview would be larger than 8000 px; pass a smaller px_per_m")
    top = 26
    cw, ch = int(math.ceil(W * px_per_m)), int(math.ceil(H * px_per_m)) + top + 22
    cv = Canvas(cw, ch)

    def P(x, z):
        return ((x - X0) * px_per_m, (z - Z0) * px_per_m + top)

    regions = snap["regions"]
    # ground
    cv.rect(0, top, cw, top + H * px_per_m, (52, 58, 52))
    for rid, r in regions.items():
        for z in r["state"]["zones"]:
            col = hex_rgb(cfg.zone_types.get(z["zone"], "#888888"))
            x0, y0 = P(z["rect"][0], z["rect"][1])
            x1, y1 = P(z["rect"][2], z["rect"][3])
            cv.rect(x0, y0, x1, y1, col)
    # seam bands + grid
    for rid in cfg.region_ids():
        bx0, bz0, bx1, bz1 = cfg.bounds(rid)
        B = cfg.seam_width
        for d in cfg.neighbors(rid):
            if d in ("E",):
                a, b = P(bx1 - B, bz0), P(bx1, bz1)
            elif d == "W":
                a, b = P(bx0, bz0), P(bx0 + B, bz1)
            elif d == "N":
                a, b = P(bx0, bz0), P(bx1, bz0 + B)
            elif d == "S":
                a, b = P(bx0, bz1 - B), P(bx1, bz1)
            else:
                continue
            cv.rect(a[0], a[1], b[0], b[1], (255, 255, 255), alpha=0.08)
    for rid, r in regions.items():
        for p in r["state"]["paths"].values():
            col = PATH_COLORS.get(p["kind"], (200, 200, 200))
            pts = [P(*q) for q in p["points"]]
            for i in range(len(pts) - 1):
                cv.line(pts[i], pts[i + 1], col, max(1.0, p["width"] * px_per_m))
    for rid, r in regions.items():
        for e in sorted(r["state"]["entities"].values(), key=lambda e: e["pos"][1]):
            poly = [P(*q) for q in C.entity_poly(e)]
            cv.polygon(poly, _entity_color(e))
            if e.get("solid", True) and max(e["footprint"]) * px_per_m >= 4:
                cv.outline(poly, (20, 20, 20))
            if max(e["footprint"]) * px_per_m < 2:  # tiny props: draw a visible marker
                x, y = P(e["pos"][0], e["pos"][2])
                cv.circle(x, y, 1.5, _entity_color(e))
    for rid, r in regions.items():
        for n in r["state"]["npcs"].values():
            x, y = P(n["pos"][0], n["pos"][2])
            cv.circle(x, y, max(2.5, px_per_m * 0.6), (255, 255, 255))
            cv.circle(x, y, max(1.5, px_per_m * 0.4), (60, 120, 255))
    for rid in cfg.region_ids():
        bx0, bz0, bx1, bz1 = cfg.bounds(rid)
        a, b = P(bx0, bz0), P(bx1, bz1)
        cv.outline([a, (b[0], a[1]), b, (a[0], b[1])], (255, 255, 255))
        label = rid + (f" {holders[rid]}" if holders and holders.get(rid) else "")
        cv.text(a[0] + 4, a[1] + 4, label[:40], (255, 255, 255))
    cv.text(6, 6, (title or f"{cfg.name}  {cfg.cols}X{cfg.rows} REGIONS  {cfg.region_size:g}M")[:80], (255, 230, 150))
    n_e = sum(len(r["state"]["entities"]) for r in regions.values())
    n_p = sum(len(r["state"]["paths"]) for r in regions.values())
    n_n = sum(C.npc_total(r["state"]) for r in regions.values())
    cv.text(6, ch - 16, f"ENTITIES {n_e}  PATHS {n_p}  NPCS {n_n}  NORTH UP  1PX={1/px_per_m:.2f}M", (220, 220, 220))
    with open(out_path, "wb") as f:
        f.write(cv.png())
    return {"path": out_path, "width": cw, "height": ch, "px_per_m": px_per_m}
