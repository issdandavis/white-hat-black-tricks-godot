"""Ban list: names, places and terms owned by the works we studied. Patterns from them are fine; their names are not.

Generated worlds, the static data tables and any LLM flavour text are scanned with these (word-boundary, case-
insensitive). Very common English words that also happen to be character names (e.g. 'kite') are deliberately NOT
listed, because the ban is about recognisable IP, not about ordinary vocabulary.
"""
import re

BANNED_TERMS = [
    # Sword Art Online
    "sword art online", "aincrad", "kirito", "asuna", "kayaba", "nervegear", "cardinal system", "alfheim", "gun gale",
    # Solo Leveling
    "solo leveling", "jin-woo", "jinwoo", "sung jin", "shadow monarch", "hunters association",
    # Tower of God
    "tower of god", "twenty-fifth bam", "khun aguero", "headon", "zahard",
    # Omniscient Reader's Viewpoint
    "omniscient reader", "kim dokja", "yoo joonghyuk", "dokkaebi", "star stream",
    # Log Horizon
    "log horizon", "elder tale", "shiroe", "round table alliance",
    # The Gamer
    "han jihan", "id create", "id escape",
    # Overlord
    "nazarick", "ainz", "momonga", "yggdrasil", "ooal gown",
    # .hack
    ".hack", "the world r:2", "chaos gate", "mac anu", "data drain",
    # Shangri-La Frontier
    "shangri-la frontier", "sunraku", "lycagon", "wezaemon", "ctarnidd", "seven colossi",
    # Mushoku Tensei
    "mushoku tensei", "rudeus", "teleportation labyrinth", "manatite hydra",
]

_PATTERNS = [(t, re.compile(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", re.I)) for t in BANNED_TERMS]


_ANY = re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(re.escape(t) for t in BANNED_TERMS) + r")(?![A-Za-z0-9])", re.I)


def find_banned(text):
    """Return the banned terms that occur in text (empty list when clean)."""
    s = str(text)
    if not _ANY.search(s):          # fast path: one combined regex
        return []
    return [t for t, p in _PATTERNS if p.search(s)]


def walk_strings(obj, path="$"):
    """Yield (json_path, string) for every string (keys included) inside a JSON-like object."""
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield f"{path}.{k}#key", str(k)
            yield from walk_strings(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from walk_strings(v, f"{path}[{i}]")


def scan(obj):
    """[(json_path, term)] for every banned term found anywhere in obj."""
    out, seen = [], {}
    for p, s in walk_strings(obj):
        if s not in seen:
            seen[s] = find_banned(s)
        for t in seen[s]:
            out.append((p, t))
    return out
