"""Sims-style residents. Needs decay every day; zones "advertise" what they offer (The Sims' smart objects):
a resident scores each offer by how badly it needs it (Maslow-ish curve) and how far away it is, then picks
among the top few (a seeded random pick, like The Sims, so people are not perfect optimisers).
Unmet needs and unemployment become zoning demand for the mayors."""
from . import profiles as P

NEEDS = ("hunger", "energy", "hygiene", "social", "fun")
DECAY = {"hunger": 45.0, "energy": 35.0, "hygiene": 25.0, "social": 20.0, "fun": 22.0}
REACH = 2600.0           # effective metres (travel-time weighted) a resident will go for an errand
COMMUTE_REACH = 9000.0   # effective metres for a job (highways make satellites commutable)
PERSONAS = {"campus": "student", "downtown": "office worker", "industrial": "mill hand", "harbor": "dock worker",
            "commercial": "shop clerk", "farm": "orchard hand", "logging": "logger", "roadside": "truck-stop cook",
            "rodeo": "stable hand", "civic": "nurse", "park": "ranger"}


class Resident:
    __slots__ = ("id", "home", "town", "job", "job_kind", "needs", "money", "bad_days", "persona", "arrived")

    def __init__(self, rid, home, town, day):
        self.id = rid
        self.home = home
        self.town = town
        self.job = -1
        self.job_kind = None
        self.needs = {k: 40.0 for k in NEEDS}
        self.money = 50.0
        self.bad_days = 0
        self.persona = "newcomer"
        self.arrived = day

    def mood(self):
        return sum(self.needs.values()) / len(self.needs)

    def to_json(self, R):
        x, z = R.xz(self.home)
        return {"id": self.id, "town": R.settlements[self.town]["id"], "home": [round(x, 1), round(z, 1)],
                "job": None if self.job < 0 else [round(v, 1) for v in R.xz(self.job)], "job_kind": self.job_kind,
                "persona": self.persona, "mood": round(self.mood(), 1), "money": round(self.money, 1),
                "needs": {k: round(v, 1) for k, v in self.needs.items()}}


def curve(level):
    """How much a need matters: urgent (low) needs dominate, like The Sims' motive curves."""
    x = (100.0 - level) / 200.0
    return x * x * 4.0


def live_day(R, day, rng, fields, access):
    """Advance every resident one day. Returns per-town unmet-need counters."""
    weekend = day % 7 in (5, 6)
    unmet = [dict() for _ in R.settlements]
    for res in R.residents:
        n = res.needs
        for k in NEEDS:
            n[k] -= DECAY[k]
        if res.job >= 0 and not weekend:
            res.money += 16.0
            n["social"] += 8.0
        res.money -= 4.0
        acts = 3 if weekend else 2
        a_home = access[res.home]
        for _ in range(acts):
            offers = []
            for kind, ad in P.ADS.items():
                if kind == "rodeo" and not weekend:
                    continue
                f = fields.get(kind)
                if f is None or a_home < 0:
                    continue
                dist = f.get(a_home)
                if dist is None or dist > REACH:
                    continue
                atten = 1.0 / (1.0 + dist / 900.0)
                score = sum(v * curve(n.get(need, 100.0)) for need, v in ad.items()) * atten
                if score > 0:
                    offers.append((score, kind))
            want = min(NEEDS, key=lambda k: (n[k], k))
            if not offers:
                if n[want] < 0 and want in ("hunger", "fun", "social"):
                    unmet[res.town][want] = unmet[res.town].get(want, 0) + 1
                continue
            offers.sort(key=lambda t: (-t[0], t[1]))
            top = offers[:3]
            score, kind = top[rng.randrange(len(top))]
            for need, v in P.ADS[kind].items():
                n[need] += v
            res.money -= 2.0
            best_for_want = any(want in P.ADS[k] for _s, k in offers)
            if not best_for_want and n[want] < 0 and want in ("hunger", "fun", "social"):
                unmet[res.town][want] = unmet[res.town].get(want, 0) + 1
        home_level = R.level[res.home] if R.zone[res.home] == "residential" else 0
        n["energy"] += 55.0 + 8.0 * home_level
        n["hygiene"] += 35.0 + 5.0 * home_level
        crowd = R.crowding.get(res.home, 1.0)
        if crowd > 1.0:
            n["energy"] -= 10.0 * (crowd - 1.0)
        for k in NEEDS:
            n[k] = max(-100.0, min(100.0, n[k]))
        res.money = max(-50.0, min(500.0, res.money))
        res.bad_days = res.bad_days + 1 if res.mood() < -15.0 or res.money < -40 else 0
    return unmet
