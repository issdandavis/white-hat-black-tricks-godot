"""Corridor profile: numbers measured on a real road corridor (see corridor.py) that steer the branch-road agent and
the per-settlement street presets. A profile is plain JSON (schema "region-sim-corridor/1"); it holds statistics only,
no OSM geometry."""
import json
import os

from .errors import BadInput

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILE_DIR = os.path.join(ROOT, "profiles")
SCHEMA = "region-sim-corridor/1"
BRANCH_KINDS = ("driveway", "farm_lane", "logging_spur", "trailhead_road", "resort_lane", "connector", "subdivision")
QKEYS = ("p10", "p25", "p50", "p75", "p90")


def find_profile(name_or_path):
    if os.path.isfile(name_or_path):
        return name_or_path
    p = os.path.join(PROFILE_DIR, name_or_path if name_or_path.endswith(".json") else name_or_path + ".json")
    if os.path.isfile(p):
        return p
    raise BadInput(f"corridor profile not found: {name_or_path} (looked in {PROFILE_DIR}; "
                   f"available: {', '.join(list_profiles()) or 'none'})")


def list_profiles():
    if not os.path.isdir(PROFILE_DIR):
        return []
    return sorted(f[:-5] for f in os.listdir(PROFILE_DIR) if f.endswith(".json"))


def _need(d, path):
    cur = d
    for k in path.split("."):
        if not isinstance(cur, dict) or k not in cur:
            raise BadInput(f"corridor profile is missing '{path}'")
        cur = cur[k]
    return cur


class CorridorProfile:
    def __init__(self, doc, path=""):
        self.doc, self.path = doc, path
        if doc.get("schema") != SCHEMA:
            raise BadInput(f"not a corridor profile (schema {doc.get('schema')!r}, want {SCHEMA!r})")
        self.id = doc.get("id", "profile")
        self.name = doc.get("name", self.id)
        hw = _need(doc, "highway")
        for sec in ("gap_m", "kind_mix", "kinds"):
            _need(hw, sec)
        for ctx in ("open", "approach"):
            q = _need(hw, f"gap_m.{ctx}")
            for k in QKEYS:
                if not isinstance(q.get(k), (int, float)) or q[k] <= 0:
                    raise BadInput(f"corridor profile gap_m.{ctx}.{k} must be a positive number")
            mix = _need(hw, f"kind_mix.{ctx}")
            if not mix or abs(sum(mix.values()) - 1.0) > 0.02:
                raise BadInput(f"corridor profile kind_mix.{ctx} must sum to 1")
            for k in mix:
                if k not in BRANCH_KINDS:
                    raise BadInput(f"corridor profile has an unknown branch kind {k!r}")
        for k, v in hw["kinds"].items():
            if k not in BRANCH_KINDS:
                raise BadInput(f"corridor profile has an unknown branch kind {k!r}")
            q = v.get("length_m", {})
            if not all(isinstance(q.get(x), (int, float)) for x in QKEYS):
                raise BadInput(f"corridor profile kinds.{k}.length_m needs {', '.join(QKEYS)}")
        self.hw = hw
        self.towns = doc.get("town_presets", {})
        self.kind_map = doc.get("settlement_kind_map", {})
        self.targets = doc.get("targets", {})

    @classmethod
    def load(cls, name_or_path):
        p = find_profile(name_or_path)
        try:
            with open(p) as f:
                doc = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            raise BadInput(f"cannot read corridor profile {p}: {e}")
        return cls(doc, p)

    # ---------------------------------------------------------------- sampling helpers
    @staticmethod
    def sample(rng, q, lo=None, hi=None):
        """Inverse-CDF draw from a quantile table {p10..p90}; tails extrapolated, optional clamp."""
        p10, p25, p50, p75, p90 = (float(q[k]) for k in QKEYS)
        lo_v = max(lo if lo is not None else 0.0, p10 * 0.4)
        hi_v = p90 * 1.5 if hi is None else hi
        pts = [(0.0, lo_v), (0.10, p10), (0.25, p25), (0.50, p50), (0.75, p75), (0.90, p90), (1.0, max(hi_v, p90))]
        u = rng.random()
        for (a, va), (b, vb) in zip(pts, pts[1:]):
            if u <= b:
                t = (u - a) / (b - a)
                return va + (vb - va) * t
        return pts[-1][1]

    def gap_m(self, rng, ctx):
        q = self.hw["gap_m"]["open" if ctx != "approach" else "approach"]
        return self.sample(rng, q, hi=float(self.hw.get("gap_max_m", q["p90"] * 2.0)))

    def kind_weights(self, ctx):
        return dict(self.hw["kind_mix"]["open" if ctx != "approach" else "approach"])

    def preset_for(self, settlement_kind):
        arch = self.kind_map.get(settlement_kind)
        if arch and arch in self.towns:
            return arch, self.towns[arch]
        return None, None
