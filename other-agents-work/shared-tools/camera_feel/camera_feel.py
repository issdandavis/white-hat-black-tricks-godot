#!/usr/bin/env python3
"""camera_feel: engine-free camera-feel math for third/first-person game cameras. MIT License, original work.

Every function is pure (no globals) so any engine can port it; the Godot port lives in
/workspace/college-hacker-game/tools/camera_rig_godot/addon/camera_rig/cam_math.gd and is checked against the
golden vectors this module writes (`camera_feel.py vectors`).

Contents
  damper(x, goal, halflife, dt)                exact exponential follow (frame-rate independent)
  spring(x, v, goal, halflife, dt)             exact critically damped spring (no overshoot from rest)
  spring_angle(...)                            same on a wrapped angle (shortest way round)
  stick_curve(x, y, deadzone, exponent)        radial deadzone + response curve for a thumbstick
  AccelRamp                                    "turn boost" after the stick is held at the edge
  mouse_degrees(counts, sens)                  counts -> degrees (0.022 deg/count at sens 1, the common FPS scale)
  zoom_sensitivity_scale(base, zoom)           keep aim feel constant when the FOV narrows (tan ratio)
  vfov_from_hfov / hfov_from_vfov              FOV conversions (degrees)
  fov_for_magnification(base, mag)             scope / binocular zoom
  Heart, Breath                                exertion -> sway, breath-hold steady with a recovery penalty
  sway(t, heart, steady, amp)                  figure-8 aim sway (yaw, pitch) in radians
  head_bob(phase, amp_v, amp_h)                step-synced bob (x, y) in metres; phase advances with distance
  look_ahead(vx, vz, seconds, max_m)           lead the camera in the move direction
  shoulder_clearance(offset, hit, margin)      shrink the shoulder offset when a wall is beside the head

CLI (exit 0 ok, 1 fail, 2 bad input):
  camera_feel.py vectors [--out FILE]          write golden vectors JSON (stdout by default)
  camera_feel.py curve --deadzone 0.15 --exponent 2.0 [--json]   print a stick response table
  camera_feel.py settle --halflife 0.12        how long a spring takes to reach 10/1/0.1 % of a step
"""
import argparse
import json
import math
import sys

LN2 = math.log(2.0)
EPS = 1e-5


# ------------------------------------------------------------------ smoothing
def halflife_to_damping(halflife):
    return (4.0 * LN2) / (max(halflife, 0.0) + EPS)


def damper(x, goal, halflife, dt):
    """Exponential follow: after `halflife` seconds half the gap is closed. Exact for any dt."""
    if halflife <= 0.0:
        return goal
    return goal + (x - goal) * math.pow(2.0, -dt / halflife)


def spring(x, v, goal, halflife, dt):
    """Critically damped spring (D. Holden, "Spring-It-On", halflife convention). Returns (x, v).
    Exact closed form, so 1 step of 0.1 s == 6 steps of 1/60 s for a fixed goal."""
    if halflife <= 0.0:
        return goal, 0.0
    y = halflife_to_damping(halflife) / 2.0
    j0 = x - goal
    j1 = v + j0 * y
    e = math.exp(-y * dt)
    return e * (j0 + j1 * dt) + goal, e * (v - j1 * y * dt)


def wrap_angle(a):
    """Wrap to (-pi, pi]."""
    a = math.fmod(a + math.pi, 2.0 * math.pi)
    if a <= 0.0:
        a += 2.0 * math.pi
    return a - math.pi


def spring_angle(x, v, goal, halflife, dt):
    """Spring toward `goal` the short way round; the result is unwrapped relative to x (no jumps)."""
    g = x + wrap_angle(goal - x)
    return spring(x, v, g, halflife, dt)


def settle_time(halflife, fraction):
    """Seconds until a spring released from rest is within `fraction` of the step (bisection on the closed form)."""
    if halflife <= 0.0:
        return 0.0
    y = halflife_to_damping(halflife) / 2.0
    lo, hi = 0.0, 1.0
    while math.exp(-y * hi) * (1.0 + y * hi) > fraction:
        hi *= 2.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if math.exp(-y * mid) * (1.0 + y * mid) > fraction:
            lo = mid
        else:
            hi = mid
    return hi


# ------------------------------------------------------------------ input curves
def stick_curve(x, y, deadzone=0.15, exponent=2.0, outer=0.98):
    """Radial deadzone, rescaled so output starts at 0 just past the deadzone and reaches 1 at `outer`;
    magnitude ** exponent gives fine control near the centre. Direction is preserved. Returns (x, y)."""
    r = math.hypot(x, y)
    if r <= deadzone or r == 0.0:
        return 0.0, 0.0
    n = min(1.0, (r - deadzone) / max(outer - deadzone, EPS))
    m = math.pow(n, exponent)
    return x / r * m, y / r * m


class AccelRamp:
    """Extra turn speed after the stick has been held past `edge` for `delay` s, ramping to `boost` over `ramp` s.
    Any drop below the edge resets it (so precise aiming never gets boosted)."""

    def __init__(self, edge=0.9, delay=0.25, ramp=0.4, boost=1.6):
        self.edge, self.delay, self.ramp, self.boost = edge, delay, ramp, boost
        self.held = 0.0

    def step(self, magnitude, dt):
        if magnitude < self.edge:
            self.held = 0.0
            return 1.0
        self.held += dt
        k = min(1.0, max(0.0, (self.held - self.delay) / max(self.ramp, EPS)))
        return 1.0 + (self.boost - 1.0) * k


def mouse_degrees(counts, sensitivity, deg_per_count=0.022):
    return counts * sensitivity * deg_per_count


def zoom_sensitivity_scale(base_vfov_deg, zoom_vfov_deg):
    """tan ratio: at 2x zoom the view turns half as far per count, so the reticle moves the same screen distance."""
    return math.tan(math.radians(zoom_vfov_deg) / 2.0) / math.tan(math.radians(base_vfov_deg) / 2.0)


# ------------------------------------------------------------------ field of view
def vfov_from_hfov(hfov_deg, aspect):
    return math.degrees(2.0 * math.atan(math.tan(math.radians(hfov_deg) / 2.0) / aspect))


def hfov_from_vfov(vfov_deg, aspect):
    return math.degrees(2.0 * math.atan(math.tan(math.radians(vfov_deg) / 2.0) * aspect))


def fov_for_magnification(base_vfov_deg, magnification):
    m = max(magnification, 1e-3)
    return math.degrees(2.0 * math.atan(math.tan(math.radians(base_vfov_deg) / 2.0) / m))


# ------------------------------------------------------------------ hunting feel
class Heart:
    """0 = calm, 1 = pounding. Rises with exertion (0..1 per second of sprint) and settles back slowly."""

    def __init__(self, rise=0.35, fall=0.12):
        self.rise, self.fall, self.value = rise, fall, 0.0

    def step(self, exertion, dt):
        if exertion > 0.0:
            self.value = min(1.0, self.value + self.rise * exertion * dt)
        else:
            self.value = max(0.0, self.value - self.fall * dt)
        return self.value


class Breath:
    """Hold breath to steady aim. `air` drains while holding (faster when the heart is up); at 0 you are forced
    to exhale and sway is worse for `penalty_s`. steady(): sway multiplier (0.12 holding, 1.0 normal, 1.6 gasping)."""

    def __init__(self, hold_s=4.0, recover_s=3.0, penalty_s=1.5):
        self.hold_s, self.recover_s, self.penalty_s = hold_s, recover_s, penalty_s
        self.air, self.holding, self.penalty = 1.0, False, 0.0

    def step(self, want_hold, heart, dt):
        self.penalty = max(0.0, self.penalty - dt)
        can = self.penalty <= 0.0 and self.air > 0.0
        self.holding = bool(want_hold and can)
        if self.holding:
            self.air = max(0.0, self.air - dt / self.hold_s * (1.0 + heart))
            if self.air <= 0.0:
                self.holding = False
                self.penalty = self.penalty_s
        else:
            self.air = min(1.0, self.air + dt / self.recover_s)
        return self.steady()

    def steady(self):
        if self.holding:
            return 0.12
        if self.penalty > 0.0:
            return 1.6
        return 1.0


def sway(t, heart=0.0, steady=1.0, amp=0.006):
    """Figure-8 (1:2 Lissajous) sway in radians. Calm: ~0.35 deg, slow; pounding heart: ~3x wider and faster."""
    a = amp * (1.0 + 2.0 * heart) * steady
    f = 0.45 + 0.55 * heart
    w = 2.0 * math.pi * f * t
    return a * math.sin(w), a * 0.6 * math.sin(2.0 * w + 0.7)


def head_bob(phase, amp_v=0.035, amp_h=0.02):
    """phase in steps (1.0 = one footfall). Vertical dips twice per stride, sideways once."""
    return amp_h * math.sin(math.pi * phase), -amp_v * abs(math.sin(math.pi * phase))


def look_ahead(vx, vz, seconds=0.25, max_m=1.2):
    lx, lz = vx * seconds, vz * seconds
    m = math.hypot(lx, lz)
    if m > max_m:
        lx, lz = lx / m * max_m, lz / m * max_m
    return lx, lz


def shoulder_clearance(offset, hit_distance, margin=0.2):
    """Largest usable sideways offset (same sign as `offset`) when a ray to the side hit at `hit_distance` (None = clear)."""
    if hit_distance is None:
        return offset
    room = max(0.0, hit_distance - margin)
    return math.copysign(min(abs(offset), room), offset)


# ------------------------------------------------------------------ golden vectors
def vectors():
    v = {"format": "camera-feel-vectors/1", "damper": [], "spring": [], "spring_angle": [], "stick_curve": [],
         "fov": [], "zoom_scale": [], "sway": [], "head_bob": [], "breath": [], "settle": []}
    for x, g, h, dt in [(0.0, 1.0, 0.1, 1 / 60), (5.0, -2.0, 0.25, 0.1), (1.0, 1.0, 0.2, 0.5), (3.0, 0.0, 0.05, 1 / 30)]:
        v["damper"].append({"in": [x, g, h, dt], "out": damper(x, g, h, dt)})
    for x, vel, g, h, dt in [(0.0, 0.0, 1.0, 0.1, 1 / 60), (4.0, -3.0, 0.0, 0.2, 0.1), (62.0, 0.0, 40.0, 0.15, 1 / 120),
                             (-1.0, 5.0, 2.0, 0.3, 0.05)]:
        xo, vo = spring(x, vel, g, h, dt)
        v["spring"].append({"in": [x, vel, g, h, dt], "out": [xo, vo]})
    for x, vel, g, h, dt in [(3.0, 0.0, -3.0, 0.1, 1 / 60), (-3.1, 0.0, 3.1, 0.2, 0.1), (0.5, 1.0, 0.2, 0.1, 0.05)]:
        xo, vo = spring_angle(x, vel, g, h, dt)
        v["spring_angle"].append({"in": [x, vel, g, h, dt], "out": [xo, vo]})
    for x, y, dz, e in [(0.1, 0.0, 0.15, 2.0), (0.5, 0.5, 0.15, 2.0), (1.0, 0.0, 0.2, 1.5), (-0.3, 0.6, 0.1, 1.0)]:
        v["stick_curve"].append({"in": [x, y, dz, e], "out": list(stick_curve(x, y, dz, e))})
    for b, a in [(70.0, 16 / 9), (90.0, 4 / 3)]:
        v["fov"].append({"in": [b, a], "vfov": vfov_from_hfov(b, a), "hfov": hfov_from_vfov(b, a),
                         "mag2": fov_for_magnification(b, 2.0), "mag4": fov_for_magnification(b, 4.0)})
    for b, z in [(70.0, 35.0), (62.0, 62.0)]:
        v["zoom_scale"].append({"in": [b, z], "out": zoom_sensitivity_scale(b, z)})
    for t, hr, st in [(0.0, 0.0, 1.0), (0.37, 0.5, 1.0), (1.2, 1.0, 0.12)]:
        v["sway"].append({"in": [t, hr, st], "out": list(sway(t, hr, st))})
    for p in [0.0, 0.25, 0.5, 1.5]:
        v["head_bob"].append({"in": [p], "out": list(head_bob(p))})
    b = Breath()
    trace = []
    for i in range(120):          # 6 s at 20 Hz: hold the whole time, heart 0.5
        trace.append(round(b.step(True, 0.5, 0.05), 6))
    v["breath"].append({"in": {"hold": True, "heart": 0.5, "dt": 0.05, "steps": 120}, "steady_trace": trace})
    for h in [0.1, 0.25]:
        v["settle"].append({"in": [h, 0.01], "out": settle_time(h, 0.01)})
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(prog="camera_feel", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("vectors")
    p.add_argument("--out")
    p = sub.add_parser("curve")
    p.add_argument("--deadzone", type=float, default=0.15)
    p.add_argument("--exponent", type=float, default=2.0)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("settle")
    p.add_argument("--halflife", type=float, required=True)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if a.cmd == "vectors":
        text = json.dumps(vectors(), indent=1)
        if a.out:
            with open(a.out, "w") as f:
                f.write(text + "\n")
        else:
            print(text)
        return 0
    if a.cmd == "curve":
        if not (0.0 <= a.deadzone < 0.9) or a.exponent <= 0:
            print("deadzone must be in [0, 0.9) and exponent > 0", file=sys.stderr)
            return 2
        rows = [{"stick": round(i / 10, 2), "out": round(stick_curve(i / 10, 0, a.deadzone, a.exponent)[0], 4)}
                for i in range(11)]
        print(json.dumps(rows) if a.json else "\n".join("%4.1f -> %.3f" % (r["stick"], r["out"]) for r in rows))
        return 0
    if a.cmd == "settle":
        if a.halflife < 0:
            print("halflife must be >= 0", file=sys.stderr)
            return 2
        for fr in (0.1, 0.01, 0.001):
            print("%5.1f %% left after %.3f s" % (fr * 100, settle_time(a.halflife, fr)))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
