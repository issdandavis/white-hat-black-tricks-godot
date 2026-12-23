"""Load, validate and normalize NPC definitions; instantiate archetypes.

Stable import surface for other tools (e.g. world_build)::

    from agentic_npc import load_definition, validate_definition, instantiate_archetype, list_archetypes
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union

from . import catalog, timeutil
from .errors import DefinitionError, Issue
from .jsonschema_lite import validate as schema_validate

DATA_DIR = Path(__file__).resolve().parent / "data"
SCHEMA_PATH = DATA_DIR / "npc_definition.schema.json"
ARCHETYPE_DIR = DATA_DIR / "archetypes"
SCHEMA_VERSION = "1.0"

TUNING_DEFAULTS = {"schedule_adherence": 0.8, "randomness": 0.05, "stm_capacity": 12, "ltm_capacity": 64,
                   "memory_decay": 0.02, "reflect_every_ticks": 36, "chattiness": 0.5}
STYLE_DEFAULTS = {"humor": "none", "register": "casual", "max_words": 30, "catchphrases": [], "taboo": []}
LINE_FIELDS = {"name", "place", "partner", "time"}
_FIELD_RE = re.compile(r"\{([^{}]*)\}")
_PARAM_RE = re.compile(r"\$\{([a-z_][a-z0-9_]*)\}")

Source = Union[str, Path, Dict[str, Any]]


@lru_cache(maxsize=1)
def _schema() -> Dict[str, Any]:
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_schema() -> Dict[str, Any]:
    """The JSON Schema (draft 2020-12) for NPC definitions, as a dict."""
    return copy.deepcopy(_schema())


def _read(src: Source) -> (Dict[str, Any], str):
    if isinstance(src, dict):
        return copy.deepcopy(src), f"<definition {src.get('id', '?')}>"
    p = Path(src)
    if not p.is_file():
        raise DefinitionError(str(p), [Issue("$", "definition file not found")])
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f), str(p)
    except json.JSONDecodeError as e:
        raise DefinitionError(str(p), [Issue(f"line {e.lineno} col {e.colno}", f"invalid JSON: {e.msg}")]) from None


FOLLOW_RE = re.compile(r"(^|[_:. -])(follow|chase|stalk|tail|shadow|seek|pursue)([_:. -]|$)", re.I)
HARD_RULE = "HARD RULE: NPCs never follow Jules (the player)"


def forbidden_targets() -> set:
    return set(catalog.load_catalog().get("forbidden_targets", ["player", "jules"]))


def _mentions_player(text: str) -> bool:
    t = str(text).lower()
    return t in forbidden_targets() or re.search(r"(^|[^a-z0-9])(player|jules)($|[^a-z0-9])", t) is not None


def follow_player_issues(d: Dict[str, Any]) -> List[Issue]:
    """Every way a definition could make an NPC follow/seek the player. All are errors."""
    out: List[Issue] = []
    E = lambda p, m: out.append(Issue(p, f"{m}; {HARD_RULE}"))  # noqa: E731
    ident = d.get("identity", {})
    for f in ("home", "start_place"):
        if f in ident and _mentions_player(ident[f]):
            E(f"$.identity.{f}", f"'{ident[f]}' is the player, not a place")
    for i, s in enumerate(d.get("schedule", [])):
        if _mentions_player(s.get("place", "")):
            E(f"$.schedule[{i}].place", f"schedule goes to '{s['place']}'")
        if FOLLOW_RE.search(str(s.get("action", ""))):
            E(f"$.schedule[{i}].action", f"'{s['action']}' is a follow/chase action")
    for i, dr in enumerate(d.get("drives", [])):
        if FOLLOW_RE.search(str(dr.get("id", ""))) or _mentions_player(dr.get("id", "")):
            E(f"$.drives[{i}].id", f"drive '{dr.get('id')}' is about following/seeking the player")
    for i, a in enumerate(d.get("actions", {}).get("custom", [])):
        p = f"$.actions.custom[{i}]"
        if FOLLOW_RE.search(str(a.get("id", ""))):
            E(f"{p}.id", f"custom action '{a.get('id')}' follows/chases someone")
        if any(FOLLOW_RE.search(str(t)) for t in a.get("tags", [])):
            E(f"{p}.tags", "custom action is tagged as follow/chase")
        if a.get("affordance") and _mentions_player(a["affordance"]):
            E(f"{p}.affordance", f"affordance '{a['affordance']}' is the player")
        for f in a.get("pre", []) + a.get("post", []):
            if _mentions_player(f.split(":", 1)[-1]) or FOLLOW_RE.search(f):
                E(f"{p}", f"fact '{f}' ties the action to the player's position")
    for i, aid in enumerate(d.get("actions", {}).get("allowed", [])):
        if FOLLOW_RE.search(str(aid)):
            E(f"$.actions.allowed[{i}]", f"'{aid}' is a follow/chase action")
    return out


def _semantic(d: Dict[str, Any]) -> List[Issue]:
    issues: List[Issue] = follow_player_issues(d)
    E = lambda p, m: issues.append(Issue(p, m))  # noqa: E731
    W = lambda p, m: issues.append(Issue(p, m, "warning"))  # noqa: E731
    cat = catalog.catalog_actions()
    custom = d["actions"].get("custom", [])
    for i, c in enumerate(custom):
        if c["id"] in cat:
            E(f"$.actions.custom[{i}].id", f"'{c['id']}' already exists in the catalog; pick a new id")
        if c.get("min_ticks", 1) > c.get("max_ticks", 1):
            E(f"$.actions.custom[{i}]", "min_ticks must be <= max_ticks")
        cat[c["id"]] = catalog.normalize_action(c)
    allowed = d["actions"]["allowed"]
    for i, a in enumerate(allowed):
        if a not in cat:
            E(f"$.actions.allowed[{i}]", f"unknown action '{a}' (catalog: {', '.join(sorted(cat))})")
    if "idle" not in allowed:
        E("$.actions.allowed", "must include 'idle' (the fallback when nothing else is possible)")
    acts = {a: cat[a] for a in allowed if a in cat}
    ident = d["identity"]
    for aid, a in acts.items():
        if a["at_home"] and "home" not in ident:
            E("$.identity.home", f"action '{aid}' happens at home, so identity.home is required")
        if a["affordance"] and "{job}" in a["affordance"] and "job" not in ident:
            E("$.identity.job", f"action '{aid}' uses affordance '{a['affordance']}', so identity.job is required")
    # schedule
    sched = d["schedule"]
    for i, s in enumerate(sched):
        p = f"$.schedule[{i}]"
        if s["from"] == s["to"]:
            E(p, "'from' and 'to' are equal; use distinct times")
        if s["action"] not in allowed:
            E(f"{p}.action", f"'{s['action']}' is not in actions.allowed")
        elif s["action"] in acts and acts[s["action"]]["pre"]:
            E(f"{p}.action", f"scheduled action '{s['action']}' has preconditions {acts[s['action']]['pre']}; schedule only directly doable actions")
        elif s["action"] in acts and acts[s["action"]]["at_home"] and s["place"] != ident.get("home"):
            E(f"{p}.place", f"'{s['action']}' happens at home ('{ident.get('home')}'), not '{s['place']}'")
    for i in range(len(sched)):
        for j in range(i + 1, len(sched)):
            a, b = sched[i], sched[j]
            days = set(a.get("days", timeutil.WEEKDAYS)) & set(b.get("days", timeutil.WEEKDAYS))
            if not days or a["from"] == a["to"] or b["from"] == b["to"]:
                continue
            if _overlap(a["from"], a["to"], b["from"], b["to"]):
                E(f"$.schedule[{j}]", f"overlaps schedule[{i}] ({a['from']}-{a['to']}) on {', '.join(sorted(days))}")
    ids = [s.get("id") for s in sched if s.get("id")]
    if len(ids) != len(set(ids)):
        E("$.schedule", "schedule ids must be unique")
    # relationships / knowledge
    seen = set()
    for i, r in enumerate(d["relationships"]):
        if r["target"] == d["id"]:
            E(f"$.relationships[{i}].target", "an NPC cannot have a relationship with itself")
        if r["target"] in seen:
            E(f"$.relationships[{i}].target", f"duplicate relationship with '{r['target']}'")
        if r["target"] in ("player", "jules"):
            W(f"$.relationships[{i}].target", "relationships with the player are tracked by the game, not the NPC brain")
        seen.add(r["target"])
    keys = [k["key"] for k in d["knowledge"]]
    for i, k in enumerate(keys):
        if keys.index(k) != i:
            E(f"$.knowledge[{i}].key", f"duplicate knowledge key '{k}'")
    # dialogue
    style = d["dialogue"]["style"]
    taboo = [t.lower() for t in style.get("taboo", [])]
    for pool, lines in d["dialogue"]["lines"].items():
        for i, line in enumerate(lines):
            for f in _FIELD_RE.findall(line):
                if f not in LINE_FIELDS:
                    E(f"$.dialogue.lines.{pool}[{i}]", f"unknown template field '{{{f}}}' (allowed: {', '.join(sorted(LINE_FIELDS))})")
            for t in taboo:
                if contains_taboo(line, t):
                    E(f"$.dialogue.lines.{pool}[{i}]", f"line contains taboo word '{t}'")
    # coverage
    for n in d["needs"]:
        if not any(a["needs"].get(n, 0) > 0 for a in acts.values()):
            W(f"$.needs.{n}", f"no allowed action restores '{n}'; it will only ever fall")
    for i, dr in enumerate(d.get("drives", [])):
        if dr["need"] != "schedule" and dr["need"] not in d["needs"]:
            W(f"$.drives[{i}].need", f"drive boosts '{dr['need']}' but the NPC has no such need")
    return issues


def contains_taboo(text: str, word: str) -> bool:
    """Whole-word/phrase, case-insensitive ('loser' does not match 'closers')."""
    return re.search(r"(?<![A-Za-z0-9])" + re.escape(word.lower()) + r"(?![A-Za-z0-9])", text.lower()) is not None


def _overlap(a0: str, a1: str, b0: str, b1: str) -> bool:
    def segs(x0: str, x1: str):
        s, e = timeutil.parse_hhmm(x0), timeutil.parse_hhmm(x1)
        return [(s, e)] if s < e else [(s, 1440), (0, e)]
    return any(s1 < e2 and s2 < e1 for s1, e1 in segs(a0, a1) for s2, e2 in segs(b0, b1))


def validate_definition(src: Source, world: Optional["World"] = None) -> List[Issue]:  # noqa: F821
    """Return all issues (errors and warnings) for one definition. Never raises for bad content."""
    try:
        data, _ = _read(src)
    except DefinitionError as e:
        return e.issues
    issues = schema_validate(data, _schema())
    if issues:
        return issues + [i for i in follow_player_issues(data) if i.path not in {x.path for x in issues}]
    issues = _semantic(data)
    if world is not None and not [i for i in issues if i.severity == "error"]:
        issues += check_against_world(normalize(data), world)
    return issues


def check_against_world(d: Dict[str, Any], world) -> List[Issue]:
    issues: List[Issue] = []
    E = lambda p, m: issues.append(Issue(p, m))  # noqa: E731
    W = lambda p, m: issues.append(Issue(p, m, "warning"))  # noqa: E731
    ident = d["identity"]
    for f in ("home", "start_place"):
        if f in ident and not world.has(ident[f]):
            E(f"$.identity.{f}", f"place '{ident[f]}' is not in world '{world.id}'")
    acts = catalog.actions_for(d)
    for i, s in enumerate(d["schedule"]):
        if not world.has(s["place"]):
            E(f"$.schedule[{i}].place", f"place '{s['place']}' is not in world '{world.id}'")
            continue
        if world.is_private(s["place"]) and s["place"] != ident.get("home"):
            E(f"$.schedule[{i}].place", f"'{s['place']}' is someone's private home, not this NPC's")
        a = acts.get(s["action"])
        if a and a["affordance"]:
            need = format_affordance(a["affordance"], d)
            if not world.affords(s["place"], need):
                E(f"$.schedule[{i}].place", f"'{s['place']}' does not afford '{need}' (needed by '{s['action']}')")
        if not world.is_open(s["place"], timeutil.parse_hhmm(s["from"])):
            W(f"$.schedule[{i}].place", f"'{s['place']}' is closed at {s['from']}")
    for n in d["needs"]:
        ok = False
        for a in acts.values():
            if a["needs"].get(n, 0) <= 0:
                continue
            if a["affordance"] is None and not a["at_home"]:
                ok = True
            elif any(_doable_at(a, pid, d, world) for pid in world.place_ids):
                ok = True
        if not ok:
            W(f"$.needs.{n}", f"no place in world '{world.id}' lets this NPC restore '{n}'")
    return issues


def format_affordance(aff: str, d: Dict[str, Any]) -> str:
    return aff.replace("{job}", d["identity"].get("job", "_none_"))


def _doable_at(a: Dict[str, Any], pid: str, d: Dict[str, Any], world) -> bool:
    if (a["at_home"] or world.is_private(pid)) and pid != d["identity"].get("home"):
        return False
    return a["affordance"] is None or world.affords(pid, format_affordance(a["affordance"], d))


def normalize(data: Dict[str, Any]) -> Dict[str, Any]:
    """Fill optional fields with defaults (does not validate)."""
    d = copy.deepcopy(data)
    ident = d["identity"]
    ident.setdefault("placeholder", False)
    ident.setdefault("speed", 2.0)
    ident.setdefault("tags", [])
    d["personality"].setdefault("quirks", [])
    d.setdefault("drives", [])
    style = d["dialogue"]["style"]
    for k, v in STYLE_DEFAULTS.items():
        style.setdefault(k, copy.deepcopy(v))
    d["actions"].setdefault("custom", [])
    g = d.setdefault("guardrails", {})
    g.setdefault("never_seek_player", True)
    g.setdefault("content_rating", "PG-13")
    t = d.setdefault("tuning", {})
    for k, v in TUNING_DEFAULTS.items():
        t.setdefault(k, v)
    for i, s in enumerate(d["schedule"]):
        s.setdefault("id", f"s{i}")
        s.setdefault("days", list(timeutil.WEEKDAYS))
    for k in d["knowledge"]:
        k.setdefault("shareable", True)
    return d


def load_definition(src: Source, world=None, strict_warnings: bool = False) -> Dict[str, Any]:
    """Load + validate + normalize. Raises DefinitionError listing every error (and warnings if strict)."""
    data, source = _read(src)
    issues = schema_validate(data, _schema())
    if not issues:
        issues = _semantic(data)
        if world is not None and not [i for i in issues if i.severity == "error"]:
            issues += check_against_world(normalize(data), world)
    bad = [i for i in issues if i.severity == "error" or strict_warnings]
    if bad:
        raise DefinitionError(source, [Issue(i.path, i.message, "error") for i in bad])
    return normalize(data)


def load_definitions(srcs: Iterable[Source], world=None) -> List[Dict[str, Any]]:
    """Load several; also checks id uniqueness. Directories expand to their *.json files (sorted)."""
    out: List[Dict[str, Any]] = []
    for s in expand_sources(srcs):
        out.append(load_definition(s, world))
    ids = [d["id"] for d in out]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise DefinitionError("<set>", [Issue("$.id", f"duplicate NPC id(s): {', '.join(dup)}")])
    return out


def expand_sources(srcs: Iterable[Source]) -> List[Source]:
    out: List[Source] = []
    for s in srcs:
        if isinstance(s, (str, Path)) and Path(s).is_dir():
            files = sorted(Path(s).glob("*.json"))
            if not files:
                raise DefinitionError(str(s), [Issue("$", "directory has no *.json definitions")])
            out.extend(files)
        else:
            out.append(s)
    return out


def cross_check(defs: List[Dict[str, Any]]) -> List[Issue]:
    """Set-level warnings: relationship targets that are not in the set."""
    ids = {d["id"] for d in defs}
    issues = []
    for d in defs:
        for i, r in enumerate(d["relationships"]):
            if r["target"] not in ids:
                issues.append(Issue(f"{d['id']}:$.relationships[{i}].target",
                                    f"'{r['target']}' is not in this set (kept, but inactive in sims)", "warning"))
    return issues


def definition_hash(d: Dict[str, Any]) -> str:
    blob = json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:12]


# ---- archetypes -----------------------------------------------------------------------------
def list_archetypes() -> List[Dict[str, Any]]:
    """[{archetype_id, title, description, params}] for every built-in archetype, sorted by id.

    STABLE CONTRACT (world_build/npc_refs.py): keep this function name and the 'archetype_id' key. world_build
    refers to NPCs as '<archetype_id>[.<variant>]'; the part before the first '.' must be one of these ids.
    """
    out = []
    for p in sorted(ARCHETYPE_DIR.glob("*.json")):
        with open(p, encoding="utf-8") as f:
            a = json.load(f)
        out.append({k: a.get(k) for k in ("archetype_id", "title", "description", "params")})
    return out


ARCHETYPE_REF_RE = re.compile(r"^([a-z][a-z0-9_]{0,47})(?:\.([a-z][a-z0-9_]{0,47}))?$")


def parse_archetype_ref(ref: str):
    """'student.skater' -> ('student', 'skater'); 'barista' -> ('barista', None). Format used by world_build."""
    m = ARCHETYPE_REF_RE.match(ref or "")
    if not m:
        raise DefinitionError("<archetype>", [Issue("$", f"bad archetype ref {ref!r}; expected '<archetype>' or '<archetype>.<variant>'")])
    return m.group(1), m.group(2)


def load_archetype(archetype_id: str) -> Dict[str, Any]:
    if not re.match(r"^[a-z][a-z0-9_]{0,47}$", archetype_id or ""):
        raise DefinitionError("<archetype>", [Issue("$", f"bad archetype id {archetype_id!r}")])
    p = ARCHETYPE_DIR / f"{archetype_id}.json"
    if not p.is_file():
        known = ", ".join(a["archetype_id"] for a in list_archetypes())
        raise DefinitionError("<archetype>", [Issue("$", f"unknown archetype '{archetype_id}' (known: {known})")])
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _subst(node: Any, params: Dict[str, str], missing: set) -> Any:
    if isinstance(node, str):
        def rep(m):
            k = m.group(1)
            if k not in params:
                missing.add(k)
                return m.group(0)
            return str(params[k])
        return _PARAM_RE.sub(rep, node)
    if isinstance(node, list):
        return [_subst(x, params, missing) for x in node]
    if isinstance(node, dict):
        return {k: _subst(v, params, missing) for k, v in node.items()}
    return node


def instantiate_archetype(archetype_id: str, npc_id: str, display_name: str,
                          params: Optional[Dict[str, str]] = None,
                          overrides: Optional[Dict[str, Any]] = None, world=None) -> Dict[str, Any]:
    """Build a full, validated (normalized) definition from an archetype.

    params fill ``${param}`` slots (defaults come from the archetype). ``overrides`` is a dict of dotted paths
    (e.g. {"personality.traits.extraversion": 0.9}) applied before validation.
    """
    archetype_id, variant = parse_archetype_ref(archetype_id)
    arch = load_archetype(archetype_id)
    vals = {k: v.get("default") for k, v in (arch.get("params") or {}).items()}
    unknown = set(params or {}) - set(vals)
    if unknown:
        raise DefinitionError(f"<archetype {archetype_id}>", [Issue("$.params", f"unknown param(s) {sorted(unknown)}; known: {sorted(vals)}")])
    vals.update(params or {})
    vals.update({"id": npc_id, "name": display_name})
    missing: set = set()
    body = _subst(arch["template"], {k: v for k, v in vals.items() if v is not None}, missing)
    if missing:
        raise DefinitionError(f"<archetype {archetype_id}>", [Issue("$.params", f"missing value for param(s) {sorted(missing)}")])
    d = {"schema_version": SCHEMA_VERSION, "id": npc_id, "archetype": archetype_id}
    if variant:
        d["variant"] = variant
    d.update(body)
    d.setdefault("identity", {})["display_name"] = display_name
    for path, value in (overrides or {}).items():
        set_path(d, path, value)
    return load_definition(d, world)


def set_path(d: Dict[str, Any], dotted: str, value: Any) -> None:
    parts = dotted.split(".")
    node = d
    for p in parts[:-1]:
        if p not in node or not isinstance(node[p], dict):
            node[p] = {}
        node = node[p]
    node[parts[-1]] = value
