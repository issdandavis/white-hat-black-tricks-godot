"""Seeded Dive-world generator.

generate(seed, rank, theme, floors, keywords) -> a JSON-ready dict (schema dive_worlds/1). The same arguments always
give byte-identical JSON: every random choice comes from a sub-RNG derived from sha256(seed | purpose labels), lists are
built in fixed orders and nothing reads the clock or the environment.
"""
import hashlib
import random
import string

from . import data as D

SCHEMA = "dive_worlds/1"
FLOOR_WORDS = ["Steps", "Halls", "Crossing", "Depths", "Heights", "Rings", "Terraces", "Causeway", "Spiral", "Commons"]
GENERATOR_VERSION = "1.0.0"


class GenError(ValueError):
    """Bad generator input (CLI exit code 2)."""


# ------------------------------------------------------------------ rng helpers
def rng(seed, *labels):
    h = hashlib.sha256(("|".join([str(seed)] + [str(x) for x in labels])).encode("utf-8")).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


def seed_from_keywords(words):
    h = hashlib.sha256(("kw|" + "|".join(w.lower() for w in words)).encode("utf-8")).digest()
    return int.from_bytes(h[:4], "big")


def weighted(r, table):
    """table: list of (item, weight) in a fixed order."""
    total = sum(w for _, w in table)
    if total <= 0:
        return table[0][0]
    x = r.uniform(0, total)
    acc = 0.0
    for item, w in table:
        acc += w
        if x <= acc:
            return item
    return table[-1][0]


# ------------------------------------------------------------------ keyword mode
def _norm_kw(w):
    w = str(w).strip().lower()
    if not w or len(w) > 24 or any(c not in string.ascii_lowercase + "-" for c in w):
        raise GenError(f"keyword {w!r} must be 1-24 letters (a-z or '-')")
    return w


def keyword_profile(words):
    """Map three keywords to theme/level/modifiers, .hack-style. Unknown words are hashed onto a slot entry."""
    if not isinstance(words, (list, tuple)) or len(words) != 3:
        raise GenError("keyword mode needs exactly three keywords, e.g. rusted,boiling,giant")
    ws = [_norm_kw(w) for w in words]
    prof = {"keywords": ws, "slots": [], "level_delta": 0, "population": 1.0, "light": None, "loops_delta": 0.0,
            "enemy_bias": None, "rules": [], "hidden_bonus": 0, "loot_bonus": 0, "theme": None}
    for slot, w in enumerate(ws, start=1):
        table = D.KEYWORDS[slot]
        known = w in table
        key = w if known else sorted(table)[int(hashlib.sha256(f"{slot}|{w}".encode()).hexdigest(), 16) % len(table)]
        e = table[key]
        prof["slots"].append({"slot": slot, "word": w, "known": known, "mapped_to": key})
        prof["level_delta"] += e.get("level", 0)
        if slot == 1:
            prof["theme"] = e["theme"]
        elif slot == 2:
            prof["population"] = e.get("population", 1.0)
            prof["light"] = e.get("light")
            prof["loops_delta"] = e.get("loops", 0.0)
            prof["hidden_bonus"] = e.get("hidden_bonus", 0)
            prof["loot_bonus"] = e.get("loot_bonus", 0)
        else:
            prof["enemy_bias"] = e.get("enemy_bias")
            prof["rules"].append(e["rule"])
    t = prof["level_delta"]
    prof["rank"] = "E" if t <= -1 else "D" if t <= 1 else "C" if t <= 3 else "B" if t <= 5 else "A" if t <= 7 else "S"
    prof["gate_code"] = " . ".join(ws)
    return prof


# ------------------------------------------------------------------ code-lock puzzles (CampusOS tie)
def _caesar(word, k):
    return "".join(chr((ord(c) - 97 + k) % 26 + 97) if "a" <= c <= "z" else c for c in word)


CODE_PUZZLES = {
    # kind: (tier, signature, prompt, skill, example-maker, reference)
    "sum_evens": (1, "unlock(nums)", "Return the sum of the even numbers in nums.", "loops and conditionals",
                  lambda r: [[r.randint(0, 30) for _ in range(r.randint(3, 6))]], lambda nums: sum(n for n in nums if n % 2 == 0)),
    "reverse_glyphs": (1, "unlock(glyphs)", "Return the list of glyph codes in reverse order.", "lists",
                       lambda r: [[r.choice(["A7", "K2", "Z9", "Q4", "M1", "X3"]) for _ in range(r.randint(3, 5))]],
                       lambda g: list(reversed(g))),
    "count_up_nodes": (1, "unlock(pings)", "pings is a list of [host, status]. Return how many hosts are 'up'.",
                       "lists of lists (same idea as the HarborNet Ping Report lab)",
                       lambda r: [[[f"node{i}.dive", r.choice(["up", "down"])] for i in range(r.randint(3, 5))]],
                       lambda p: sum(1 for _, s in p if s == "up")),
    "caesar_shift": (2, "unlock(word, k)", "Shift every lowercase letter in word forward by k (z wraps to a).", "strings",
                     lambda r: ["".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(r.randint(4, 7))), r.randint(1, 5)],
                     _caesar),
    "max_signal": (2, "unlock(signals)", "signals maps node -> strength. Return the node with the strongest signal.",
                   "dictionaries", lambda r: [{f"n{i}": r.randint(1, 99) for i in range(r.randint(3, 5))}],
                   lambda s: max(sorted(s), key=lambda k: s[k]) if s else ""),
    "sort_by_priority": (3, "unlock(tasks)", "tasks is a list of [name, priority]. Return the names, highest priority first "
                         "(ties keep their order).", "sorting", lambda r: [[[f"t{i}", r.randint(1, 5)] for i in range(r.randint(3, 6))]],
                         lambda t: [n for n, _ in sorted(t, key=lambda x: -x[1])]),
    "binary_to_int": (3, "unlock(bits)", "bits is a string of 0s and 1s. Return its value as a whole number.", "number bases",
                      lambda r: ["".join(r.choice("01") for _ in range(r.randint(4, 8)))], lambda b: int(b, 2) if b else 0),
}


def make_code_puzzle(r, tier):
    kinds = [k for k in sorted(CODE_PUZZLES) if CODE_PUZZLES[k][0] <= tier]
    kind = r.choice(kinds)
    _, sig, prompt, skill, mk, ref = CODE_PUZZLES[kind]
    examples = []
    for _ in range(3):
        args = mk(r)
        examples.append({"args": args, "expect": ref(*args)})
    return {"kind": kind, "signature": sig, "prompt": prompt, "skill": skill, "examples": examples, "hidden_tests": 3 + tier}


def check_code_puzzle(p):
    """True if every example's expect matches the reference implementation."""
    if p.get("kind") not in CODE_PUZZLES:
        return False
    ref = CODE_PUZZLES[p["kind"]][5]
    return all(ref(*e["args"]) == e["expect"] for e in p.get("examples", []))


# ------------------------------------------------------------------ floor layout
def _nbrs(c, cols, rows):
    x, y = c
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < cols and 0 <= ny < rows:
            yield (nx, ny)


def layout_floor(r, cols, rows, n_rooms):
    """Grow a spanning tree of grid cells from the west-middle cell. Returns (cells_in_order, parent dict)."""
    start = (0, rows // 2)
    cells, parent, placed = [start], {start: None}, {start}
    while len(cells) < n_rooms:
        cand = []
        for c in cells:
            deg = sum(1 for p in parent if parent[p] == c) + (0 if parent[c] is None else 1)
            for nb in _nbrs(c, cols, rows):
                if nb not in placed:
                    cand.append(((c, nb), 1.0 / (1 + deg) + 0.15 * (c[0])))  # favour branching and pushing east
        if not cand:
            break
        c, nb = weighted(r, cand)
        cells.append(nb)
        parent[nb] = c
        placed.add(nb)
    return cells, parent


def _children(parent):
    ch = {c: [] for c in parent}
    for c, p in parent.items():
        if p is not None:
            ch[p].append(c)
    return ch


def _depths(cells, parent):
    d = {}
    for c in cells:  # cells are in insertion order, parents always earlier
        d[c] = 0 if parent[c] is None else d[parent[c]] + 1
    return d


def _subtree(c, ch):
    out, stack = set(), [c]
    while stack:
        x = stack.pop()
        out.add(x)
        stack.extend(ch[x])
    return out


# ------------------------------------------------------------------ helpers for content
def _lighting(theme_id, role, red=False, light_mod=None):
    base = dict(D.LIGHTING[D.THEMES[theme_id]["lighting"]])
    over = {"safe_town": "safe_warm", "boss_gate": "boss_rim", "hidden": "hidden_dim"}.get(role)
    if over:
        base.update(D.LIGHTING[over])
    if light_mod == "dim":
        base["sun_energy"] = round(base["sun_energy"] * 0.7, 3)
    elif light_mod == "hot":
        base["glow_intensity"] = round(base["glow_intensity"] * 1.2, 3)
    elif light_mod == "cold":
        base["ambient_color"] = "#4a6a8a"
    if red:
        base.update(D.LIGHTING["red_gate"])
    base["preset"] = D.THEMES[theme_id]["lighting"] + (f"+{over}" if over else "") + ("+red_gate" if red else "")
    return base


def _music(theme_id, role, rank, phase=None):
    t = D.THEMES[theme_id]
    intensity = min(3, 1 + D.RANKS.index(rank) // 2 + (1 if role in ("boss", "arena") else 0))
    tag = f"dive/{theme_id}/{role}" + (f"_p{phase}" if phase else "") + f"/i{intensity}"
    stems = {"town": ["pad", "melody", "light_perc"], "boss": ["drums", "bass", "lead", "choir"],
             "arena": ["drums", "bass", "lead"], "code": ["pulse", "arp"], "puzzle": ["pad", "arp"],
             "trial": ["drums", "arp", "lead"], "hidden": ["pad", "music_box"], "explore": ["pad", "perc"],
             "victory": ["fanfare"], "red_gate": ["drone", "heartbeat", "lead"]}.get(role, ["pad"])
    return {"cue": tag, "bpm": t["bpm"] + (8 if role in ("boss", "arena", "trial") else 0) - (12 if role in ("town", "hidden") else 0),
            "mood": t["music_mood"], "stems": stems, "loop": role not in ("victory",)}


def _enemies(r, theme_id, rank, n_kinds, bias, population, boss_room=False):
    fam = D.THEMES[theme_id]["enemies"]
    lo, hi = D.RANK_RULES[rank]["level"]
    roles = ["grunt", "ranged", "tank", "swarm", "elite"]
    table = [(ro, (3 if ro == "grunt" else 2 if ro in ("ranged", "swarm") else 1) + (3 if ro == bias else 0)) for ro in roles]
    out, used = [], set()
    for _ in range(n_kinds * 3):
        if len(out) >= n_kinds:
            break
        ro = weighted(r, table)
        name = r.choice(fam[ro])
        if name in used:
            continue
        used.add(name)
        lvl = r.randint(lo, hi) + (2 if ro == "elite" else 0)
        base = {"grunt": 4, "ranged": 2, "tank": 1, "swarm": 6, "elite": 1}[ro]
        cnt = max(1, int(round(base * population * (1.3 if boss_room else 1.0))))
        out.append({"name": name, "role": ro, "level": lvl, "count": cnt, "on_defeat": "de-res"})
    return out


def _loot(r, theme_id, rank, rolls, bonus=0, carryback=False):
    w = dict(D.RANK_RULES[rank]["loot_weights"])
    if bonus:
        for k in ("rare", "epic", "legendary"):
            w[k] = w[k] + 4 * bonus
    items = D.THEMES[theme_id]["loot"]
    entries = []
    for i, it in enumerate(items):
        rar = weighted(rng(r.random(), "rar", i), [(k, v) for k, v in w.items()])
        entries.append({"item": it, "rarity": rar, "weight": w[rar] or 1, "color": D.RARITY_COLORS[rar]})
    lo = (D.RANKS.index(rank) + 1) * 10
    out = {"rolls": rolls, "entries": entries, "credits": [lo, lo * 3]}
    if carryback:
        out["carryback"] = {"kind": r.choice(D.CARRYBACK), "note": "Cosmetic that also shows up on Jules in the Real World."}
    return out


KIND_TITLES = {
    "time_trial": "Trial of Speed", "survive_waves": "Trial of Nerve", "no_hit_run": "Trial of Focus",
    "escort_drone": "Trial of Care", "parkour_bell": "Trial of Footing",
    "pressure_plates": "Plate Court", "light_beams": "Beam Room", "glyph_memory": "Glyph Vault", "weight_scales": "Scale Hall",
    "clear_waves": "Arena", "hold_point": "Hold", "tag_elites": "Chase Ring",
}


def _title(r, theme_id, archetype, kind=None):
    words = {
        "safe_town": ["Waypoint", "Rest Plaza", "Lantern Square", "Save Garden"],
        "code_lock": ["Terminal Door", "Locked Relay", "Cipher Gate", "Patch Room"],
        "boss_gate": ["Boss Gate", "Guardian Hall", "Sealed Door", "Crown Room"],
        "hidden": ["Hidden Cache", "Secret Nook", "Off-Map Room", "Glitch Pocket"],
    }.get(archetype)
    noun = KIND_TITLES.get(kind) if kind in KIND_TITLES else r.choice(words or ["Room"])
    return f"{r.choice(D.THEMES[theme_id]['name_a'])} {noun}"


def _objective(r, archetype, rank, room_id, sigil=None, tier=1):
    if archetype == "safe_town":
        return {"type": "rest", "text": "Rest, trade and touch the waypoint to save. No combat here.", "combat": False}
    if archetype == "trial":
        kind = r.choice(D.TRIAL_KINDS)
        n = {"time_trial": r.randint(40, 75), "survive_waves": 2 + tier, "no_hit_run": 1, "escort_drone": 1,
             "parkour_bell": 3 + tier}[kind]
        txt = {"time_trial": f"Reach the bell in {n} seconds.", "survive_waves": f"Survive {n} waves.",
               "no_hit_run": "Cross the hall without being tagged.", "escort_drone": "Escort the courier drone to the far door.",
               "parkour_bell": f"Ring {n} bells across the rooftops."}[kind]
        return {"type": kind, "count": n, "text": txt, "grants": sigil}
    if archetype == "puzzle":
        kind = r.choice(D.PUZZLE_KINDS)
        n = 3 + tier + r.randint(0, 1)
        txt = {"pressure_plates": f"Step on {n} plates in the order the lights show.",
               "light_beams": f"Turn {n} mirrors so the beam reaches the crystal.",
               "glyph_memory": f"Repeat a {n}-glyph sequence.", "weight_scales": f"Balance the scales using {n} weights."}[kind]
        return {"type": kind, "count": n, "text": txt, "grants": sigil}
    if archetype == "mob_arena":
        kind = r.choice(D.ARENA_KINDS)
        n = {"clear_waves": 2 + tier, "hold_point": 45 + 15 * tier, "tag_elites": 1 + tier}[kind]
        txt = {"clear_waves": f"Clear {n} waves.", "hold_point": f"Hold the point for {n} seconds.",
               "tag_elites": f"Tag {n} elites before they reach the gate."}[kind]
        return {"type": kind, "count": n, "text": txt}
    if archetype == "code_lock":
        return {"type": "code_lock", "text": "Open the terminal and write the unlock program.", "grants": sigil}
    if archetype == "boss_gate":
        return {"type": "defeat_boss", "text": "Hold every sigil on this floor, open the gate, defeat the guardian."}
    return {"type": "discover", "text": "Find the way in, then open the cache."}


# ------------------------------------------------------------------ main entry
def generate(seed=None, rank=None, theme=None, floors=None, keywords=None):
    prof = None
    if keywords:
        prof = keyword_profile(keywords)
        if seed is None:
            seed = seed_from_keywords(prof["keywords"])
        theme = theme or prof["theme"]
        rank = rank or prof["rank"]
    if seed is None:
        seed = 1
    if isinstance(seed, bool) or not isinstance(seed, int) or not (0 <= seed < 2 ** 63):
        raise GenError(f"seed must be a whole number from 0 to 2^63-1 (got {seed!r})")
    if theme is None:
        theme = sorted(D.THEMES)[rng(seed, "theme").randrange(len(D.THEMES))]
    if theme not in D.THEMES:
        raise GenError(f"unknown theme {theme!r}; choose one of: {', '.join(sorted(D.THEMES))}")
    rank = (rank or "C")
    rank = str(rank).upper()
    if rank not in D.RANKS:
        raise GenError(f"unknown rank {rank!r}; choose one of: {' '.join(D.RANKS)}")
    rules = D.RANK_RULES[rank]
    if floors is None:
        floors = rules["floors"]
    if isinstance(floors, bool) or not isinstance(floors, int) or not (1 <= floors <= 10):
        raise GenError(f"floors must be 1-10 (got {floors!r})")

    T = D.THEMES[theme]
    population = prof["population"] if prof else 1.0
    bias = prof["enemy_bias"] if prof else None
    light_mod = prof["light"] if prof else None
    world_rules = list(prof["rules"]) if prof else []
    extra_lock = any(x.startswith("extra_lock") for x in world_rules)
    giant = any(x.startswith("giant_boss") for x in world_rules)
    loops = max(0.0, rules["loops"] + (prof["loops_delta"] if prof else 0.0))
    hidden_chance = min(1.0, rules["hidden_chance"] + 0.5 * (prof["hidden_bonus"] if prof else 0))
    loot_bonus = prof["loot_bonus"] if prof else 0

    rn = rng(seed, theme, rank, "name")
    name = f"{rn.choice(T['name_a'])} {rn.choice(T['name_b'])}"
    kwtag = ("-" + "-".join(prof["keywords"])) if prof else ""
    world_id = f"dw-{theme}-{rank.lower()}-{seed}{kwtag}"

    # red gate (pattern: high-rank gates can seal; our version keeps log-out available)
    rr = rng(seed, theme, rank, "red")
    red_floor = (rr.randint(1, floors) if rr.random() < rules["red_gate_chance"] else None)

    watchers = rng(seed, "watchers").sample(D.WATCHER_TITLES, 3)
    cols, rows = rules["grid"]
    tier = rules["puzzle_tier"]
    out_floors, messages = [], []
    msg_n = [0]

    def msg(trigger, style, text, color=None):
        msg_n[0] += 1
        m = {"id": f"m{msg_n[0]:03d}", "trigger": trigger, "style": style, "text": text,
             "color": color or (T["palette"]["warning"] if style == "warning" else T["palette"]["ui_border"])}
        messages.append(m)
        return m["id"]

    msg("on_enter_world", "window", f"[System] Gate opened: {name}. Rank {rank}. Floors: {floors}.")
    if prof:
        msg("on_enter_world", "window", f"[System] Gate code accepted: {prof['gate_code']}.")
    msg("on_enter_world", "window", "[System] Log-out is always available from the wrist menu. De-res means you reload at the lobby.")
    msg("on_enter_world", "watcher", f"[{len(watchers)} Watchers are tuned in to your run.]", T["palette"]["accent2"])

    for fi in range(1, floors + 1):
        r = rng(seed, theme, rank, "floor", fi)
        n_rooms = min(cols * rows, r.randint(*rules["rooms"]))
        cells, parent = layout_floor(r, cols, rows, n_rooms)
        ch = _children(parent)
        depth = _depths(cells, parent)
        start = cells[0]
        leaves = [c for c in cells if c != start and not ch[c]]
        boss = max(leaves, key=lambda c: (depth[c], -cells.index(c)))
        path = []
        x = boss
        while x is not None:
            path.append(x)
            x = parent[x]
        path.reverse()                                   # start .. boss
        arch = {start: "safe_town", boss: "boss_gate"}
        hidden = None
        others = [c for c in leaves if c != boss]
        if others and r.random() < hidden_chance:
            hidden = max(others, key=lambda c: (depth[c], cells.index(c)))
            arch[hidden] = "hidden"
        # code lock on the critical path (opens the door deeper toward the boss)
        locks = []
        mids = path[1:-1]
        if len(mids) >= 2:     # never the boss's own antechamber, so the lock door and the boss gate stay distinct
            locks.append(mids[min(len(mids) - 2, (2 * len(mids)) // 3)])
        else:
            free = [c for c in cells if c not in arch]
            if free:
                locks.append(free[0])
        if extra_lock:
            free = [c for c in cells if c not in arch and c not in locks]
            if free:
                locks.append(r.choice(free))
        for c in locks:
            arch[c] = "code_lock"
        rest = [c for c in cells if c not in arch]
        need = ["trial", "mob_arena", "puzzle"]
        for c in rest:
            arch[c] = need.pop(0) if need else weighted(r, [("trial", 3), ("mob_arena", 3), ("puzzle", 2)])
        if "trial" not in arch.values():      # tiny floors: make sure there is at least one sigil source
            for c in cells:
                if arch[c] in ("mob_arena", "puzzle"):
                    arch[c] = "trial"
                    break
            else:
                for c in cells:
                    if arch[c] == "hidden":
                        arch[c] = "trial"
                        hidden = None
                        break

        rid = {c: f"f{fi}.r{i:02d}" for i, c in enumerate(cells)}
        door_next = {}
        for c in locks:
            nxt = [k for k in ch[c] if k in path] if c in path else []
            if nxt and nxt[0] != boss:
                door_next[c] = nxt[0]
        # edges: tree + loops
        edges = []
        locked_sub = set()
        for c, nxt in door_next.items():
            locked_sub |= _subtree(nxt, ch)
        for c in cells[1:]:
            p = parent[c]
            if c == boss:
                kind = "dive_gate"
            elif c == hidden:
                kind = "dive_hidden"
            elif door_next.get(p) == c:
                kind = "dive_locked"
            else:
                kind = T["path"]
            edges.append({"a": rid[p], "b": rid[c], "kind": kind})
        tree_pairs = {(parent[c], c) for c in cells[1:]} | {(c, parent[c]) for c in cells[1:]}
        for c in cells:
            for nb in _nbrs(c, cols, rows):
                if nb in rid and cells.index(nb) > cells.index(c) and (c, nb) not in tree_pairs:
                    if boss in (c, nb) or hidden in (c, nb):
                        continue
                    if (c in locked_sub) != (nb in locked_sub):
                        continue
                    if r.random() < loops:
                        edges.append({"a": rid[c], "b": rid[nb], "kind": T["path"], "loop": True})

        sig_n = 0
        rooms = []
        red = red_floor == fi
        for c in cells:
            a = arch[c]
            rr2 = rng(seed, theme, rank, "room", fi, rid[c])
            sigil = None
            if a in ("trial", "puzzle") or (a == "code_lock" and c not in door_next):
                sig_n += 1
                sigil = f"f{fi}.sigil{sig_n}"
            role = D.ARCHETYPES[a]["music"]
            room = {
                "id": rid[c], "floor": fi, "cell": [c[0], c[1]], "archetype": a, "label": D.ARCHETYPES[a]["label"],
                "objective": _objective(rr2, a, rank, rid[c], sigil, tier),
                "lighting": _lighting(theme, a, red=red, light_mod=light_mod),
                "music": _music(theme, "red_gate" if (red and a == "boss_gate") else role, rank),
            }
            room["title"] = _title(rr2, theme, a, room["objective"]["type"])
            room["depth"] = depth[c]
            if sigil:
                room["grants"] = [sigil]
            if D.ARCHETYPES[a]["combat"] and a != "boss_gate":
                room["enemies"] = _enemies(rr2, theme, rank, rr2.randint(*rules["mobs"]) // 2 + 1, bias, population)
            if a in ("trial", "mob_arena", "puzzle", "code_lock"):
                room["loot"] = _loot(rr2, theme, rank, 1, loot_bonus)
            if a == "safe_town":
                room["services"] = ["waypoint_save", "vendor", "repair_bench", "party_board", "log_out_pad"]
                if fi > 1:
                    room["arrive_from"] = f"f{fi-1}.stair"
            if a == "code_lock":
                puzzle = make_code_puzzle(rr2, tier)
                opens = ("door:" + rid[door_next[c]]) if c in door_next else ("cache:" + (sigil or rid[c]))
                room["lock"] = {
                    "terminal_id": f"term-{rid[c]}", "opens": opens, "puzzle": puzzle,
                    "campusos": {"commands": [f"scan lock-{rid[c].replace('.', '-')}", f"cat /dive/{rid[c]}/lock.txt",
                                              "edit unlock.py", "run unlock.py", "submit"],
                                 "related_lab": "harbornet_diag_00" if puzzle["kind"] in ("count_up_nodes", "max_signal") else "intro_python_01",
                                 "skill": puzzle["skill"], "sandbox": "CampusOS AST sandbox (fiction on made-up systems)"},
                    "fallback": "slow brute-force minigame: no bonus loot, 2 extra in-game minutes",
                }
            if a == "hidden":
                room["hidden"] = {"condition": rr2.choice(D.HIDDEN_CONDITIONS), "reveals_edge": True}
                room["loot"] = _loot(rr2, theme, rank, 2, loot_bonus + 1, carryback=True)
                room["bounty"] = {"from_watcher": rr2.choice(watchers),
                                  "task": rr2.choice(["clear this floor without a de-res", "solve the code lock on the first run",
                                                      "finish the trial under par", "find this room before the boss"]),
                                  "reward": "rare cosmetic + Watcher favour"}
            if a == "boss_gate":
                b = dict(rr2.choice(T["bosses"]))
                lvl = D.RANK_RULES[rank]["level"][1] + 2 + (fi - 1)
                nph = rules["boss_phases"] + (1 if giant else 0) + (1 if fi == floors and floors > 1 else 0)
                nph = min(nph, 4)
                mech = list(b["mechanics"])
                phases = []
                for p in range(1, nph + 1):
                    hi = 100 - int((p - 1) * 100 / nph)
                    lo = 100 - int(p * 100 / nph)
                    phases.append({"n": p, "hp_pct": [hi, lo], "mechanic": mech[(p - 1) % len(mech)],
                                   "music": _music(theme, "boss", rank, phase=p)["cue"]})
                room["boss"] = {"name": b["name"], "title": f"Rank {rank} Floor Guardian", "level": lvl,
                                "scale": 2.0 if giant else 1.0, "phases": phases,
                                "adds": _enemies(rr2, theme, rank, 2, bias, population, boss_room=True),
                                "rule": "The gate opens only while you hold every sigil on this floor. The stair is beyond it.",
                                "intro_panels": _panels(rr2, b["name"], T)}
                room["requires"] = [f"f{fi}.sigil{i}" for i in range(1, sig_n + 1)]  # placeholder, fixed below
                room["loot"] = _loot(rr2, theme, rank, 3, loot_bonus + 1, carryback=True)
                room["stair_to"] = f"f{fi+1}.r00" if fi < floors else "exit:lobby"
            rooms.append(room)
        sig_all = [s for rm in rooms for s in rm.get("grants", [])]
        for rm in rooms:
            if rm["archetype"] == "boss_gate":
                rm["requires"] = sig_all
        boss_room = next(rm for rm in rooms if rm["archetype"] == "boss_gate")
        fr_ = rng(seed, theme, "fname", fi)
        fname = f"Floor {fi}: The {fr_.choice(T['name_a'])} {fr_.choice(FLOOR_WORDS)}"
        floor = {"index": fi, "name": fname, "grid": [cols, rows], "rooms": rooms, "edges": edges,
                 "safe_town": rid[start], "boss_room": rid[boss], "critical_path": [rid[c] for c in path],
                 "sigils": sig_all, "red_gate": red,
                 "scenario": {"number": fi, "category": "Main", "difficulty": rank,
                              "clear": [f"Collect {len(sig_all)} sigil{'s' if len(sig_all) != 1 else ''}",
                                        f"Defeat the guardian in {boss_room['title']}"],
                              "time_limit_min": rules["time_limit_min"],
                              "reward": f"{(D.RANKS.index(rank)+1)*100} Dive Credits, floor unlock",
                              "failure": "Logged out to the lobby. Banked loot stays; unbanked loot is lost.",
                              "note": "Optional: Watchers may post bounties."}}
        out_floors.append(floor)
        # messages for this floor
        sc = floor["scenario"]
        msg(f"on_enter_floor:{fi}", "scenario",
            "\n".join([f"[Main Scenario {fi} has arrived]", f"< Scenario {fi}: {fname} >", f"Category: Main",
                       f"Difficulty: {rank}", "Clear conditions:"] + [f"  {i+1}. {x}" for i, x in enumerate(sc["clear"])] +
                      [f"Time limit: {sc['time_limit_min']} minutes", f"Reward: {sc['reward']}", f"Failure: {sc['failure']}"]))
        if red:
            msg(f"on_enter_floor:{fi}", "warning", "[Warning] RED GATE. The floor exits have sealed until the guardian falls. "
                "Dive time runs 4x here: your wrist clock shows both. Log-out still works.")
        for rm in rooms:
            a = rm["archetype"]
            if a == "safe_town":
                msg(f"on_enter_room:{rm['id']}", "window", f"[System] Safe zone: {rm['title']}. Combat is disabled.")
            elif a == "boss_gate":
                msg(f"on_enter_room:{rm['id']}", "warning", f"[Warning] Floor Guardian detected: {rm['boss']['name']} (Lv {rm['boss']['level']}).")
                msg(f"on_gate_locked:{rm['id']}", "window", f"[System] The gate needs {len(rm['requires'])} sigil(s). Find them on this floor.")
                for ph in rm["boss"]["phases"][1:]:
                    msg(f"on_boss_phase:{rm['id']}:{ph['n']}", "warning", f"[Warning] {rm['boss']['name']} changes pattern: {ph['mechanic']}.")
                msg(f"on_clear:{rm['id']}", "levelup", f"[System] Floor {fi} cleared! The stair is open.")
            elif a == "code_lock":
                msg(f"on_enter_room:{rm['id']}", "window", f"[System] Terminal found. Signature: {rm['lock']['puzzle']['signature']}.")
                msg(f"on_clear:{rm['id']}", "window", f"[System] Access granted. {rm['lock']['opens'].split(':')[0].capitalize()} unlocked.")
            elif a == "hidden":
                msg(f"on_discover:{rm['id']}", "window", f"[System] Hidden area discovered: {rm['title']}.")
                msg(f"on_discover:{rm['id']}", "watcher", f"[The Watcher '{rm['bounty']['from_watcher']}' posts a bounty: {rm['bounty']['task']}.]",
                    T["palette"]["accent2"])
            elif "grants" in rm:
                msg(f"on_clear:{rm['id']}", "window", f"[System] Sigil acquired ({rm['grants'][0]}).")
        msg(f"on_clear_any_trial:{fi}", "watcher", f"[The Watcher '{watchers[fi % len(watchers)]}' likes your style.]", T["palette"]["accent2"])

    msg("on_world_clear", "levelup", f"[System] Gate cleared: {name}. Rewards banked. Returning to the lobby.")
    msg("on_logout", "window", "[System] Logged out. Unbanked loot was left behind. See you next Dive.")

    rules_obj = {"log_out_always": True, "on_defeat": "de-res and reload at the floor's safe town; unbanked loot drops",
                 "real_clock": "The town clock keeps running during a Dive (wrist clock shows the last-train time).",
                 "boss_gate": "All floor sigils required; stair beyond the boss room.", "keyword_rules": world_rules}
    overflow = None
    if rules["overflow_days"]:
        ro = rng(seed, "overflow")
        overflow = {"after_days": rules["overflow_days"],
                    "leak_site": ro.choice(["Pixel Arcade on Cafe Row", "Harbor State quad", "Student Union", "Ferry Landing",
                                            "Rec Center VR pods", "the bus shelter on Front St"]),
                    "event": "If the gate stays uncleared, harmless glitch mobs leak into this real-world spot as an AR mini-event. "
                             "Clear them with the phone scan tool; nobody gets hurt."}
    finale = _panels(rng(seed, "finale"), name, T, finale=True)
    world = {
        "schema": SCHEMA, "generator": GENERATOR_VERSION, "id": world_id, "name": name, "seed": seed, "rank": rank,
        "theme": theme, "theme_label": T["label"], "tone": T["tone"], "blurb": T["blurb"],
        "keywords": prof if prof else None, "floors_count": floors, "palette": dict(T["palette"]),
        "rarity_colors": dict(D.RARITY_COLORS), "lighting": _lighting(theme, None, light_mod=light_mod),
        "music": {"world": _music(theme, "explore", rank), "victory": _music(theme, "victory", rank),
                  "for": "MELON DIABLO (tags are stable ids; compose or map stems to them)"},
        "watchers": watchers, "red_gate": ({"floor": red_floor, "time_dilation": 4, "exits_sealed_until_boss": True,
                                           "log_out_available": True} if red_floor else None),
        "overflow": overflow, "rules": rules_obj, "floors": out_floors, "messages": messages,
        "message_styles": D.MESSAGE_STYLES, "cutscenes": {"world_clear": finale},
        "stats": {"rooms": sum(len(f["rooms"]) for f in out_floors), "edges": sum(len(f["edges"]) for f in out_floors),
                  "sigils": sum(len(f["sigils"]) for f in out_floors), "code_locks": sum(1 for f in out_floors for r_ in f["rooms"] if r_["archetype"] == "code_lock"),
                  "hidden_rooms": sum(1 for f in out_floors for r_ in f["rooms"] if r_["archetype"] == "hidden")},
    }
    return world


def _panels(r, subject, T, finale=False):
    """Manhwa-style vertical panel script (camera language only)."""
    if finale:
        beats = [("wide_establishing", ["sparkle_bokeh"], "The gate light fades to white.", None),
                 ("over_shoulder", ["glow_rim"], "The party looks back at the cleared floor.", None),
                 ("chibi_beat", ["sweat_drop"], "Someone checks the wrist clock. The last train!", "!!"),
                 ("vertical_reveal_scroll", ["screen_tone"], "Log-out. The arcade hum returns.", None)]
    else:
        beats = [("wide_establishing", ["screen_tone"], f"The sealed gate. Something huge waits behind it.", None),
                 ("extreme_closeup_eyes", ["glow_rim"], f"{subject} opens its eyes.", None),
                 ("low_angle_hero", ["speed_lines_radial", "focus_burst"], "The party steps forward.", None),
                 ("impact_frame", ["speed_lines_parallel", "chromatic_split", "ink_splash"], f"{subject}!", "BOOM"),
                 ("split_panel_faceoff", ["glow_rim"], "Guardian and challengers, face to face.", None)]
    out = []
    for i, (shot, fx, cap, sfx) in enumerate(beats):
        out.append({"n": i + 1, "shot": shot, "fx": fx, "caption": cap, "sfx": sfx,
                    "hold_s": round(1.2 + r.random() * 0.8, 2), "scroll_px": 600 + 120 * i,
                    "colors": [T["palette"]["accent"], T["palette"]["accent2"]]})
    return out
