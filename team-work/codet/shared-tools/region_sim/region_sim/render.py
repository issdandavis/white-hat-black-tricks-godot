"""PNG maps (stdlib only; reuses world_build's tiny PNG canvas + bitmap font):
height.png, rivers.png, zones.png, roads.png and overview.png (everything + legend)."""
import math
import os
import sys

from . import profiles as P
from .errors import EnvError
from .roads import STREET, ARTERIAL, HIGHWAY

WB_DIR = os.environ.get("REGION_SIM_WORLD_BUILD", os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "world_build"))


def _canvas_cls():
    if WB_DIR not in sys.path:
        sys.path.insert(0, WB_DIR)
    try:
        from world_build.preview import Canvas, hex_rgb  # noqa: F401
    except Exception as e:  # noqa: BLE001
        raise EnvError(f"world_build not importable from {WB_DIR}: {type(e).__name__}") from None
    return Canvas, hex_rgb


def hypso(h):
    stops = [(-60, (22, 58, 102)), (-1, (58, 120, 178)), (0, (196, 190, 140)), (15, (120, 168, 92)),
             (120, (86, 140, 72)), (300, (122, 128, 84)), (550, (150, 132, 110)), (800, (190, 184, 178)),
             (1000, (245, 245, 250))]
    if h <= stops[0][0]:
        return stops[0][1]
    for (h0, c0), (h1, c1) in zip(stops, stops[1:]):
        if h <= h1:
            t = (h - h0) / (h1 - h0)
            return tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
    return stops[-1][1]


class Painter:
    def __init__(self, R, px=None):
        Canvas, self.hex = _canvas_cls()
        self.R = R
        self.ps = px or max(2, min(8, 1100 // R.W))
        self.top = 34
        self.legend_w = 0
        self.Canvas = Canvas

    def new(self, legend=False):
        self.legend_w = 230 if legend else 0
        return self.Canvas(self.R.W * self.ps + self.legend_w, self.R.H * self.ps + self.top, bg=(20, 22, 28))

    def P(self, x, z):
        R = self.R
        return ((x - R.ox) / R.cell * self.ps, (z - R.oz) / R.cell * self.ps + self.top)

    def shade(self, i):
        R = self.R
        W = R.W
        c, r = i % W, i // W
        a = R.h[max(0, r - 1) * W + max(0, c - 1)]
        b = R.h[min(R.H - 1, r + 1) * W + min(W - 1, c + 1)]
        return max(0.45, min(1.35, 1.0 + (a - b) / (R.cell * 1.2)))

    def base(self, cv, mode):
        R = self.R
        ps, W = self.ps, R.W
        for i in range(W * R.H):
            h = R.h[i]
            if R.ocean[i]:
                col = hypso(h)
            elif R.lake[i]:
                col = (70, 140, 200)
            else:
                s = self.shade(i)
                if mode == "height":
                    col = tuple(min(255, int(v * s)) for v in hypso(h))
                    f = R.forest[i]
                    if f > 0.3:
                        col = tuple(int(col[k] * (1 - 0.35 * f) + (34, 92, 48)[k] * 0.35 * f) for k in range(3))
                else:
                    g = int(min(255, 150 * s))
                    t = hypso(h)
                    col = (int(g * 0.7 + t[0] * 0.3), int(g * 0.7 + t[1] * 0.3), int(g * 0.7 + t[2] * 0.3))
                    if mode == "muted" and R.forest[i] > 0.35:
                        col = (int(col[0] * 0.85), int(col[1] * 0.95), int(col[2] * 0.85))
            x0, y0 = (i % W) * ps, (i // W) * ps + self.top
            row = bytes(col) * ps
            for y in range(y0, y0 + ps):
                o = (y * cv.w + x0) * 3
                cv.px[o:o + ps * 3] = row

    def rivers(self, cv, alpha=1.0):
        for rv in self.R.rivers:
            pts = [self.P(x, z) for x, z in rv["points"]]
            for k in range(len(pts) - 1):
                w = max(1.6, rv["widths"][k] / self.R.cell * self.ps) if rv["kind"] == "river" else 1.0
                col = (60, 150, 225) if rv["kind"] == "river" else (110, 175, 230)
                cv.line(pts[k], pts[k + 1], col, width=w, alpha=alpha)

    def zones(self, cv):
        R = self.R
        ps, W = self.ps, R.W
        for i in range(W * R.H):
            k = R.zone[i]
            if k is None:
                continue
            col = self.hex(P.ZONE_COLORS[k])
            lv = R.level[i]
            x0, y0 = (i % W) * ps, (i // W) * ps + self.top
            a = 0.45 if lv == 0 else 0.7 + 0.1 * lv
            cv.rect(x0, y0, x0 + ps, y0 + ps, col, alpha=min(1.0, a))
            if lv >= 2 and ps >= 4:
                cv.rect(x0 + ps // 3, y0 + ps // 3, x0 + ps - ps // 3, y0 + ps - ps // 3, (40, 40, 48), alpha=0.25 * lv)

    def roads(self, cv, congestion=False):
        R = self.R
        cols = {STREET: (235, 235, 230), ARTERIAL: (255, 214, 90), HIGHWAY: (240, 110, 70)}
        widths = {STREET: 1.0, ARTERIAL: 1.6, HIGHWAY: 2.4}
        for (a, b), k in sorted(R.roads.edges.items(), key=lambda t: t[1]):
            pa, pb = self.P(*R.xz(a)), self.P(*R.xz(b))
            col = cols[k]
            if congestion:
                ratio = max(R.load.get(a, 0), R.load.get(b, 0)) / {STREET: 25.0, ARTERIAL: 70.0, HIGHWAY: 260.0}[k]
                if ratio > 0.6:
                    col = (230, 40, 40) if ratio > 1.0 else (240, 150, 40)
            cv.line(pa, pb, col, width=widths[k] * max(1.0, self.ps / 4.0))

    def branches(self, cv):
        R = self.R
        cols = {"driveway": (255, 205, 130), "farm_lane": (255, 235, 90), "logging_spur": (225, 140, 40),
                "trailhead_road": (90, 245, 90), "resort_lane": (70, 225, 255), "connector": (255, 160, 200),
                "subdivision": (225, 190, 255), "gas_stop": (255, 90, 70), "hamlet_street": (245, 245, 235)}
        for b in getattr(R, "branches", []):
            col = cols.get(b["kind"], (200, 170, 120))
            w = 1.4 * max(1.0, self.ps / 4.0)
            pts = [self.P(*R.xz(i)) for i in b["cells"]]
            for pa, pb in zip(pts, pts[1:]):
                cv.line(pa, pb, col, width=w)
            if b.get("feature") == "trailhead":
                x, y = pts[-1]
                cv.circle(x, y, max(2, self.ps // 3), (110, 220, 100))
            elif b.get("feature") == "lake_resort":
                x, y = pts[-1]
                cv.circle(x, y, max(2, self.ps // 3), (90, 220, 240))

    def labels(self, cv):
        for s in self.R.settlements:
            x, y = self.P(*self.R.xz(s["cell"]))
            cv.circle(x, y, 3, (255, 255, 255))
            cv.text(int(x) + 6, int(y) - 6, s["name"], (255, 255, 255), scale=2)

    def title(self, cv, text):
        cv.text(8, 8, text, (240, 240, 240), scale=3)

    def legend(self, cv, rows, y0=50):
        x0 = self.R.W * self.ps + 14
        y = y0
        for label, col in rows:
            cv.rect(x0, y, x0 + 16, y + 12, col)
            cv.text(x0 + 24, y + 1, label, (235, 235, 235), scale=2)
            y += 20
        return y

    def scale_bar(self, cv):
        R = self.R
        km_px = 1000.0 / R.cell * self.ps
        x0, y0 = 12, cv.h - 18
        cv.rect(x0, y0, x0 + km_px, y0 + 4, (255, 255, 255))
        cv.text(int(x0 + km_px + 6), y0 - 3, "1 KM", (255, 255, 255), scale=2)


def write_maps(R, out_dir, px=None):
    os.makedirs(out_dir, exist_ok=True)
    pt = Painter(R, px)
    files = {}

    def save(name, cv):
        p = os.path.join(out_dir, name)
        with open(p, "wb") as f:
            f.write(cv.png())
        files[name[:-4]] = p
    hx = pt.hex
    cv = pt.new()
    pt.base(cv, "height")
    pt.rivers(cv, alpha=0.8)
    pt.labels(cv)
    pt.title(cv, f"HEIGHT  SEED {R.seed}  PEAK {max(R.h):.0f} M")
    pt.scale_bar(cv)
    save("height.png", cv)

    cv = pt.new(legend=True)
    pt.base(cv, "gray")
    pt.rivers(cv)
    for lk in R.lakes:
        pass
    pt.labels(cv)
    pt.title(cv, f"RIVERS AND STREAMS  {sum(1 for r in R.rivers if r['kind'] == 'river')} RIVERS  "
                 f"{sum(1 for r in R.rivers if r['kind'] == 'stream')} STREAMS  {len(R.lakes)} LAKES")
    pt.legend(cv, [("RIVER", (60, 150, 225)), ("STREAM", (110, 175, 230)), ("LAKE", (70, 140, 200)),
                   ("OCEAN", (58, 120, 178))])
    pt.scale_bar(cv)
    save("rivers.png", cv)

    cv = pt.new(legend=True)
    pt.base(cv, "muted")
    pt.rivers(cv, alpha=0.7)
    pt.zones(cv)
    pt.roads(cv)
    pt.labels(cv)
    pt.title(cv, f"ZONES  DAY {R.days}  POPULATION {len(R.residents)}")
    pt.legend(cv, [(k.upper(), hx(c)) for k, c in P.ZONE_COLORS.items()])
    pt.scale_bar(cv)
    save("zones.png", cv)

    cv = pt.new(legend=True)
    pt.base(cv, "gray")
    pt.rivers(cv, alpha=0.6)
    pt.roads(cv, congestion=True)
    pt.branches(cv)
    pt.labels(cv)
    pt.title(cv, "ROADS  HIGHWAY / ARTERIAL / STREET  + TRAFFIC")
    pt.legend(cv, [("HIGHWAY", (240, 110, 70)), ("ARTERIAL", (255, 214, 90)), ("STREET", (235, 235, 230)),
                   ("BUSY 60-100%", (240, 150, 40)), ("JAMMED >100%", (230, 40, 40))]
              + ([("LOGGING SPUR", (225, 140, 40)), ("FARM LANE", (255, 235, 90)), ("DRIVEWAY", (255, 205, 130)),
                  ("TRAILHEAD RD", (90, 245, 90)), ("RESORT LANE", (70, 225, 255))] if getattr(R, "branches", None) else []))
    pt.scale_bar(cv)
    save("roads.png", cv)

    cv = pt.new(legend=True)
    pt.base(cv, "height")
    pt.rivers(cv, alpha=0.9)
    pt.zones(cv)
    pt.roads(cv)
    pt.branches(cv)
    pt.labels(cv)
    pt.title(cv, f"REGION OVERVIEW  SEED {R.seed}  DAY {R.days}  POP {len(R.residents)}")
    y = pt.legend(cv, [(k.upper(), hx(c)) for k, c in P.ZONE_COLORS.items()] +
                  [("HIGHWAY", (240, 110, 70)), ("ARTERIAL", (255, 214, 90)), ("STREET", (235, 235, 230)),
                   ("RIVER", (60, 150, 225))]
                  + ([("BRANCH ROADS", (225, 140, 40))] if getattr(R, "branches", None) else []))
    x0 = R.W * pt.ps + 14
    y += 10
    for s in R.settlements:
        st = R.day_log[-1]["towns"][s["id"]]
        cv.text(x0, y, s["name"], (255, 255, 255), scale=2)
        cv.text(x0, y + 12, f"POP {st['population']}  HAPPY {st['popularity']:.0f}", (200, 200, 200), scale=1)
        y += 26
    pt.scale_bar(cv)
    save("overview.png", cv)
    return files
