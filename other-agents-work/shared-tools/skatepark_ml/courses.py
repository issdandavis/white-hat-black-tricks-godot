"""Deterministic skatepark courses for the closed-loop A/B evaluator.

MIT License (original work for White Hat, Black Tricks).

Each course is a function of arc length ``s`` (metres along the path) returning the
path/terrain channels the live ``LocomotionSkateController`` feeds ``MLPathBender``:
path curvature, ground pitch/roll and left/right bump deltas, plus the ground height,
a ``coping`` lip indicator, a vertical *landing impulse* (downward speed the deck must
absorb at touchdown; 0 when rolling) and a *landing zone* flag used only for metrics.

Conventions (Graphy 2): curvature + = curving left; ground_roll + = right side higher;
ground_pitch + = uphill; lateral_path_err + = rider right of the path.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

G = 9.81


def _smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def _slope(fn: Callable, s, h: float = 0.01):
    return (fn(s + h) - fn(s - h)) / (2.0 * h)


def _d2(fn: Callable, s, h: float = 0.02):
    return (fn(s + h) - 2.0 * fn(s) + fn(s - h)) / (h * h)


@dataclass(frozen=True)
class Course:
    name: str
    length_m: float
    speed: float
    profile: Callable[[np.ndarray], dict]
    description: str

    def sample(self, s):
        s = np.asarray(s, dtype=np.float64)
        return self.profile(s)


def _flat_cruise(s):
    s = np.asarray(s, dtype=np.float64)
    z = np.zeros_like(s)
    return {
        "curv": 0.05 * np.sin(s * 0.25),
        "ground_y": z,
        "pitch": z.copy(),
        "roll": z.copy(),
        "bump_l": z.copy(),
        "bump_r": z.copy(),
        "coping": z.copy(),
        "impulse": z.copy(),
        "landing_zone": z.copy(),
    }


def _coping_height(s, period=3.2, lip=0.045, width=0.07):
    """Raised rounded coping lips every ``period`` metres (concrete coping / deck seams)."""
    d = np.mod(s + period / 2.0, period) - period / 2.0
    return lip * np.exp(-(d / width) ** 2)


def _bumpy_coping(s):
    s = np.asarray(s, dtype=np.float64)
    rough = lambda u: 0.035 * np.sin(u * 2.3) + 0.018 * np.sin(u * 5.1 + 0.7) + 0.010 * np.sin(u * 9.7 + 1.9)
    h = lambda u: rough(u) + _coping_height(u)
    gy = h(s)
    pitch = np.arctan(_slope(h, s))
    # left/right wheel tracks see the rough surface with a phase offset (TerrainFootIK deltas)
    b_l = np.clip((rough(s + 0.10) - rough(s)) + 0.006 * np.sin(s * 7.3), -0.25, 0.25)
    b_r = np.clip((rough(s - 0.10) - rough(s)) - 0.006 * np.sin(s * 7.3 + 0.4), -0.25, 0.25)
    d = np.mod(s + 1.6, 3.2) - 1.6
    coping = np.exp(-(d / 0.12) ** 2)
    z = np.zeros_like(s)
    return {
        "curv": 0.10 * np.sin(s * 0.21),
        "ground_y": gy,
        "pitch": np.clip(pitch, -0.6, 0.6),
        "roll": 0.05 * np.sin(s * 1.3),
        "bump_l": b_l,
        "bump_r": b_r,
        "coping": coping,
        "impulse": z,
        "landing_zone": z.copy(),
    }


def _banked_carve(s):
    """S-curve carving line through banked transitions and a bowl wall.

    Curvature swings left/right (S), banks rise on the outside of each turn, and the
    middle section climbs a bowl wall (bank up to ~45 deg, limited by the raycast clamp).
    """
    s = np.asarray(s, dtype=np.float64)
    curv = 0.22 * np.sin(s * 0.24) + 0.06 * np.sin(s * 0.61 + 1.0)
    bowl = _smoothstep((s - 14.0) / 3.0) * (1.0 - _smoothstep((s - 24.0) / 3.0))
    # bank magnitude follows turn strength; bowl adds a sustained wall
    bank_mag = np.clip(1.6 * np.abs(curv), 0.0, 0.42) + bowl * 0.40
    bank_mag = np.clip(bank_mag, 0.0, 0.80)
    # outside of a left (+) turn is the right side -> right side higher -> +roll; bowl wall on the right
    sgn = np.where(np.abs(curv) > 0.03, np.sign(curv), 0.0)
    roll = np.clip(bank_mag * sgn + bowl * 0.25, -0.85, 0.85)
    roll = np.arcsin(np.clip(roll, -0.85, 0.85))  # raycast normal -> asin, clamped +-0.6
    roll = np.clip(roll, -0.6, 0.6)
    gy = 0.9 * bowl
    pitch = np.clip(np.arctan(_slope(lambda u: 0.9 * _smoothstep((u - 14.0) / 3.0) * (1.0 - _smoothstep((u - 24.0) / 3.0)), s)), -0.6, 0.6)
    z = np.zeros_like(s)
    return {
        "curv": curv,
        "ground_y": gy,
        "pitch": pitch,
        "roll": roll,
        "bump_l": 0.012 * np.sin(s * 3.1),
        "bump_r": 0.012 * np.sin(s * 3.1 + 0.5),
        "coping": z,
        "impulse": z.copy(),
        "landing_zone": z.copy(),
    }


def bowl_of(u):
    return _smoothstep((u - 14.0) / 3.0) * (1.0 - _smoothstep((u - 24.0) / 3.0))


# Trick-landing drop course geometry -------------------------------------------------
DROP_POP_S = 8.0        # ollie pop (tail snap) point
DROP_EDGE_S = 8.6       # board leaves the top of the drop / ledge
DROP_HEIGHT = 0.75      # ledge height (m)
LAND_WINDOW_M = 3.0     # metres after touchdown counted as the landing/recovery zone


def _trick_drop(s, speed):
    s = np.asarray(s, dtype=np.float64)
    # ballistic flight after rolling off the ledge
    t_flight = np.sqrt(2.0 * DROP_HEIGHT / G)
    land_s = DROP_EDGE_S + speed * t_flight
    air = (s >= DROP_EDGE_S) & (s < land_s)
    t = np.clip((s - DROP_EDGE_S) / speed, 0.0, t_flight)
    top = 0.0
    # pop: small upward arc while the ollie lifts the board before the edge
    pop = (s >= DROP_POP_S - 0.35) & (s < DROP_EDGE_S)
    tp = np.clip((s - (DROP_POP_S - 0.35)) / (DROP_EDGE_S - (DROP_POP_S - 0.35)), 0, 1)
    rider_y = np.where(s < DROP_EDGE_S, top, np.where(air, DROP_HEIGHT - 0.5 * G * t * t, 0.0))
    rider_y = np.where(pop, 0.28 * np.sin(np.pi * tp), rider_y)
    ground_below = np.where(s < DROP_EDGE_S, 0.0, np.where(air, DROP_HEIGHT, 0.0))  # lip face then floor
    # landing impulse: vertical speed at touchdown = g * t_flight
    impulse = np.zeros_like(s)
    # distribute the touchdown impulse over ~60 ms of deck contact
    w = 0.5 * speed * 0.06
    impulse = (G * t_flight) * np.exp(-((s - land_s) / max(w, 1e-3)) ** 2)
    # pop snap: tail hits the ground -> small upward impulse signature on bumps (deck slap)
    slap = 0.03 * np.exp(-((s - DROP_POP_S) / 0.08) ** 2)
    landing_zone = ((s >= land_s) & (s <= land_s + LAND_WINDOW_M)).astype(np.float64)
    # pitch seen by the raycast: flat on top, the vertical lip face reads as steep down after edge
    pitch = np.where(air, -0.0, 0.0)
    pitch = pitch + np.where(pop, -0.10 * np.sin(np.pi * tp), 0.0)
    # touchdown compression reads as a short upward pitch kick of the deck
    pitch = pitch + 0.22 * np.exp(-((s - land_s) / 0.10) ** 2) - 0.12 * np.exp(-((s - land_s - 0.25) / 0.12) ** 2)
    bump = slap + 0.05 * np.exp(-((s - land_s) / 0.08) ** 2)
    # landing perturbs the line: the rider is knocked sideways/twisted at touchdown (handled in sim)
    return {
        "curv": 0.04 * np.sin(s * 0.2),
        "ground_y": rider_y,
        "ground_below": ground_below,
        "pitch": np.clip(pitch, -0.6, 0.6),
        "roll": np.zeros_like(s),
        "bump_l": bump,
        "bump_r": bump * 0.9,
        "coping": np.zeros_like(s),
        "impulse": impulse,
        "landing_zone": landing_zone,
        "air": air.astype(np.float64) + pop.astype(np.float64) * 0.5,
        "land_s": np.full_like(s, land_s),
    }


def make_courses(speed_flat=4.15, speed_carve=4.4, speed_bump=3.9, speed_drop=4.6) -> dict[str, Course]:
    return {
        "flat_cruise": Course("flat_cruise", 30.0, speed_flat, _flat_cruise,
                              "Flat plaza cruise with a gentle S drift"),
        "bumpy_coping": Course("bumpy_coping", 30.0, speed_bump, _bumpy_coping,
                                "Rough asphalt with rounded coping lips every 3.2 m"),
        "banked_carve": Course("banked_carve", 36.0, speed_carve, _banked_carve,
                                "S-curve carving through banked transitions and a bowl wall"),
        "trick_landing": Course("trick_landing", 20.0, speed_drop, lambda s: _trick_drop(s, speed_drop),
                                 "Ollie pop, roll off a 0.75 m ledge, touchdown and recovery"),
    }
