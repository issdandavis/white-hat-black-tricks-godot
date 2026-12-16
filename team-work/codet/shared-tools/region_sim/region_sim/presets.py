"""Street presets per settlement type, steered by measured numbers (corridor profile `town_presets`).

  grid_city        Port Angeles: a rectangular grid of short blocks, a few arterials, mostly through streets.
  highway_strip    Forks: the highway is the main street; short side streets leave it at measured spacing, mostly
                   dead ends, with one back street.
  lake_hamlet      Amanda Park: a handful of streets clustered at one crossing, some running to the water.
  river_mill_town  Hoquiam: a grid turned to follow the river, an arterial along the bank, cross streets to the
                   water, bridges only on the arterials.
Deterministic (seeded per settlement)."""
import math

from .city import disc, _line, _hw_dir, cdist
from .cprofile import CorridorProfile
from .grid import sub_rng
from .roads import STREET, ARTERIAL

PRESET_TEXT = {
    "grid_city": "a tight grid of short blocks (measured on Port Angeles)",
    "highway_strip": "the highway as main street with short dead-end side streets (measured on Forks)",
    "lake_hamlet": "a small cluster of streets around one crossing (measured on Amanda Park)",
    "river_mill_town": "a grid turned to follow the river with an arterial on the bank (measured on Hoquiam)",
    "crossing_hamlet": "a small cluster of streets around one crossing",
}
DEFAULTS = {
    "grid_city": {"block_m": 100.0, "grid_vs_highway_deg": 0.0, "dead_end_share": 0.15, "t_junction_share": 0.6},
    "highway_strip": {"block_m": 160.0, "dead_end_share": 0.5, "t_junction_share": 0.85},
    "lake_hamlet": {"block_m": 130.0, "dead_end_share": 0.45, "t_junction_share": 0.8},
    "river_mill_town": {"block_m": 110.0, "dead_end_share": 0.2, "t_junction_share": 0.65},
}


def _p(preset, key, arch):
    v = (preset or {}).get(key)
    return DEFAULTS.get(arch, {}).get(key) if v is None else v


def _cells(R, metres, lo=2):
    return max(lo, int(round(metres / R.cell)))


def _river_axis(R, s):
    """Unit vector of the river through the town (PCA of river cells near the centre); None if no river."""
    pts = [i for i in disc(R, s["cell"], s["radius"] * 1.2) if R.water[i] == 3]
    if len(pts) < 4:
        return None
    W = R.W
    mx = sum(i % W for i in pts) / len(pts)
    my = sum(i // W for i in pts) / len(pts)
    sxx = sum((i % W - mx) ** 2 for i in pts)
    syy = sum((i // W - my) ** 2 for i in pts)
    sxy = sum((i % W - mx) * (i // W - my) for i in pts)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return math.cos(th), math.sin(th)


def _rot(v, deg):
    a = math.radians(deg)
    return v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)


def _cell_off(R, c, ux, uy, a, b):
    """Cell at centre c shifted by a along u and b along its perpendicular."""
    W = R.W
    x = c % W + ux * a - uy * b
    y = c // W + uy * a + ux * b
    xi, yi = int(round(x)), int(round(y))
    if 0 <= xi < W and 0 <= yi < R.H:
        return yi * W + xi
    return -1


def apply_preset(R, s, arch, preset):
    rng = sub_rng(R.seed, f"preset:{s['id']}")
    c, rad = s["cell"], s["radius"]
    hx, hy = _hw_dir(R, s)
    block = _cells(R, _p(preset, "block_m", arch) or 100.0)
    dead = float(_p(preset, "dead_end_share", arch) or 0.2)
    if arch == "grid_city":
        ang = _p(preset, "grid_vs_highway_deg", arch) or 0.0
        ux, uy = _rot((hx, hy), ang)
        n = int(rad * 0.85)
        for k in range(-n, n + 1, block):
            for sign in (1, -1):
                st = _cell_off(R, c, ux, uy, 0, k)
                if st < 0 or R.water[st] in (1, 2):
                    continue
                arterial = (k % (block * 4) == 0)
                kind = ARTERIAL if arterial else STREET
                length = rad * 0.85 if arterial else rad * (0.5 + 0.35 * rng.random())
                _line(R, st, ux * sign, uy * sign, length, kind, allow_bridge=arterial)
            st = _cell_off(R, c, ux, uy, k, 0)
            if st >= 0 and R.water[st] not in (1, 2):
                arterial = (k % (block * 4) == 0)
                kind = ARTERIAL if arterial else STREET
                for sign in (1, -1):
                    _line(R, st, -uy * sign, ux * sign, rad * 0.85 if arterial else rad * (0.5 + 0.35 * rng.random()), kind,
                          allow_bridge=arterial)
    elif arch == "highway_strip":
        main = _line(R, c, hx, hy, rad, ARTERIAL, allow_bridge=True) + _line(R, c, -hx, -hy, rad, ARTERIAL, allow_bridge=True)
        main = sorted(set(main))
        gap = block
        k = 1
        while k < len(main) - 1:
            cell = main[k]
            for sign in (1, -1):
                if rng.random() < 0.8:
                    ln = 2 + int(rng.random() * 3) if rng.random() < dead else 5 + int(rng.random() * 3)
                    _line(R, cell, -hy * sign, hx * sign, ln, STREET)
            k += max(2, int(round(gap * (0.7 + 0.6 * rng.random()))))
        back = _cell_off(R, c, hx, hy, 0, 3)
        if back >= 0 and R.water[back] == 0:
            _line(R, back, hx, hy, rad * 0.6, STREET)
            _line(R, back, -hx, -hy, rad * 0.6, STREET)
    elif arch in ("lake_hamlet", "crossing_hamlet"):
        _line(R, c, hx, hy, rad * 0.7, ARTERIAL, allow_bridge=True)
        _line(R, c, -hx, -hy, rad * 0.7, ARTERIAL, allow_bridge=True)
        n_cross = 3
        for k in range(n_cross):
            off = (k - 1) * block
            st = _cell_off(R, c, hx, hy, off, 0)
            if st < 0 or R.water[st]:
                continue
            for sign in (1, -1):
                if rng.random() < 0.75:
                    _line(R, st, -hy * sign, hx * sign, 2 + int(rng.random() * 4), STREET)
        # one street runs to the nearest shore (lake or river) if there is one close by
        wet = [i for i in disc(R, c, rad * 1.1) if R.water[i] in (2, 3)]
        if wet:
            tgt = min(wet, key=lambda i: (cdist(R, c, i), i))
            dx, dy = tgt % R.W - c % R.W, tgt // R.W - c // R.W
            n = math.hypot(dx, dy) or 1.0
            _line(R, c, dx / n, dy / n, max(2, n - 1), STREET)
    elif arch == "river_mill_town":
        ax = _river_axis(R, s) or (hx, hy)
        ux, uy = ax
        n = int(rad * 0.85)
        bank = [i for i in disc(R, c, rad) if R.water[i] == 3]
        off = 0
        if bank:
            b = min(bank, key=lambda i: (cdist(R, c, i), i))
            off = (b % R.W - c % R.W) * (-uy) + (b // R.W - c // R.W) * ux
            off = off - 2 if off > 0 else off + 2
        for sign in (1, -1):
            st = _cell_off(R, c, ux, uy, 0, off)
            if st >= 0 and R.water[st] == 0:
                _line(R, st, ux * sign, uy * sign, rad * 0.9, ARTERIAL)
        for k in range(-n, n + 1, block):
            st = _cell_off(R, c, ux, uy, k, off)
            if st < 0 or R.water[st]:
                continue
            for sign in (1, -1):
                _line(R, st, -uy * sign, ux * sign, rad * (0.35 + 0.4 * rng.random()), ARTERIAL if k % (block * 4) == 0 else STREET,
                      allow_bridge=(k % (block * 4) == 0))
        for k in range(-n, n + 1, block * 2):
            st = _cell_off(R, c, ux, uy, 0, off + (3 if off >= 0 else -3) * 2)
            if st >= 0 and R.water[st] == 0:
                _line(R, st, ux, uy, rad * 0.7, STREET)
                _line(R, st, -ux, -uy, rad * 0.7, STREET)
            break
    # cul-de-sacs: close a few dead ends' worth of the grid by trimming nothing; dead-end share is met by short stubs
    stubs = int(dead * 6)
    cells = [i for i in disc(R, c, rad * 0.7) if R.roads.kind[i] == STREET]
    rng.shuffle(cells)
    for i in cells[:stubs]:
        d = rng.choice([(1, 0), (0, 1), (-1, 0), (0, -1)])
        _line(R, i, d[0], d[1], 2, STREET)
