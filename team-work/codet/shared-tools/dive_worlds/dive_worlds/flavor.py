"""Optional LLM flavour-text pass. Adds short titles/blurbs; never touches mechanics.

Providers come from /workspace/shared-tools/llm_playtest (grok, hf, openrouter, together, fireworks, groq, local) plus
an offline deterministic ``mock``. API keys are read by llm_playtest's resolver from the environment (e.g. XAI_API_KEY)
and are never printed, logged or written: only the env var NAME appears in reports, and error text is scrubbed.

Every suggestion is checked before it is merged: known room id, plain strings, length caps, and the originality ban
list (no names from the works we studied). Rejected suggestions are listed in the report and simply dropped.
"""
import copy
import hashlib
import json
import os
import re
import sys

from .originality import find_banned

LLM_PATH = os.environ.get("DIVE_LLM_PATH", "/workspace/shared-tools/llm_playtest")
ROOMS_MARK = "ROOMS_JSON:"
TITLE_MAX, BLURB_MAX, WORLD_MAX = 48, 220, 400
BATCH = 20


class FlavorInputError(ValueError):
    """Bad provider/model/key configuration (exit 2)."""


class FlavorEnvError(RuntimeError):
    """Network/API failure after retries (exit 3)."""


class _Result:
    def __init__(self, text):
        self.text = text
        self.usage = {"prompt": 0, "completion": len(text) // 4, "total": len(text) // 4}


class MockFlavor:
    """Offline, deterministic flavour writer. scenario: ok | malformed | banned | long."""
    SCENARIOS = ("ok", "malformed", "banned", "long")

    def __init__(self, scenario="ok"):
        if scenario not in self.SCENARIOS:
            raise FlavorInputError(f"unknown mock scenario {scenario!r}; choose from {', '.join(self.SCENARIOS)}")
        self.scenario = scenario
        self.model = "mock-flavor"
        self.calls = 0

    def describe(self):
        return {"provider": "mock", "model": self.model, "scenario": self.scenario}

    def chat(self, messages):
        self.calls += 1
        txt = messages[-1]["content"]
        rooms = json.loads(txt.split(ROOMS_MARK, 1)[1])
        if self.scenario == "malformed":
            return _Result("Sure! Here are some ideas: the rooms are cool.")
        out = {"world_blurb": f"{rooms['world']['name']}: a {rooms['world']['tone'].lower()} Dive where the floors remember you.",
               "rooms": {}}
        adjs = ["Humming", "Lantern-lit", "Quiet", "Flickering", "Glass", "Crooked", "Warm", "Echoing"]
        for r in rooms["rooms"]:
            h = int(hashlib.sha256(r["id"].encode()).hexdigest(), 16)
            title = f"{adjs[h % len(adjs)]} {r['label']}"
            blurb = f"{r['objective']} The air smells like warm circuitry and somebody's forgotten snack."
            if self.scenario == "long":
                blurb = blurb * 5
            if self.scenario == "banned" and h % 2 == 0:
                title = "Aincrad Gate"   # must be rejected by the originality filter
            out["rooms"][r["id"]] = {"title": title, "blurb": blurb}
        return _Result(json.dumps(out))


def make_client(provider, model=None, base_url=None, key_env=None, api_key_file=None, timeout=60.0,
                max_retries=2, mock_scenario="ok", env=None):
    """Returns (client, public_info). public_info never contains a key."""
    if provider == "mock":
        c = MockFlavor(mock_scenario)
        return c, c.describe()
    if LLM_PATH not in sys.path and os.path.isdir(LLM_PATH):
        sys.path.insert(0, LLM_PATH)
    try:
        from llmplay import providers as PR
        from llmplay import client as CL
    except Exception as e:  # pragma: no cover - environment
        raise FlavorEnvError(f"llm_playtest is not importable from {LLM_PATH}: {e}")
    try:
        res = PR.resolve(provider, model=model, base_url=base_url, key_env=key_env, api_key_file=api_key_file, env=env)
    except PR.ProviderError as e:
        raise FlavorInputError(str(e))
    if res.provider.offline:
        c = MockFlavor(mock_scenario)
        return c, c.describe()
    c = CL.ChatClient(res.base_url, res.api_key, res.model, timeout=timeout, max_retries=max_retries,
                      json_mode=res.provider.json_mode, temperature=0.7, max_tokens=1800)
    return c, res.public()


SYSTEM = (
    "You write short flavour text for an ORIGINAL video game's VR 'Dive' worlds (a cozy-but-exciting college life sim). "
    "Tone: anime/manhwa adventure energy, playful, never grim. Nobody dies: defeated avatars 'de-res' and reload. "
    "Hacking is always fiction on made-up systems. Use ONLY original names: never mention any existing anime, manga, "
    "manhwa, light novel, game, character or place name. Reply with ONE JSON object and nothing else: "
    '{"world_blurb": "<=400 chars", "rooms": {"<room id>": {"title": "<=48 chars", "blurb": "<=220 chars"}}}. '
    "Keep every room id exactly as given. Do not invent rooms or change mechanics."
)


def _room_brief(r):
    return {"id": r["id"], "label": r["label"], "title": r["title"], "objective": r["objective"]["text"],
            "boss": (r.get("boss") or {}).get("name")}


def _parse(text):
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", t, re.S)
    if m:
        t = m.group(1)
    if not t.startswith("{"):
        i, j = t.find("{"), t.rfind("}")
        if i < 0 or j <= i:
            raise ValueError("reply has no JSON object")
        t = t[i:j + 1]
    obj = json.loads(t)
    if not isinstance(obj, dict):
        raise ValueError("reply is not a JSON object")
    return obj


def _check_text(s, cap):
    if not isinstance(s, str) or not s.strip():
        return "not a non-empty string"
    if len(s) > cap:
        return f"longer than {cap} chars"
    b = find_banned(s)
    if b:
        return "banned name(s): " + ", ".join(b)
    return None


def flavor(world, client, info=None, batch=BATCH):
    """Return (new_world, report). The input world is not modified."""
    w = copy.deepcopy(world)
    rooms = [r for f in w["floors"] for r in f["rooms"]]
    by_id = {r["id"]: r for r in rooms}
    rep = {"provider": (info or {}).get("provider"), "model": (info or {}).get("model"), "calls": 0, "accepted": 0,
           "rejected": [], "batch_errors": [], "world_blurb": None, "tokens": 0}
    head = {"name": w["name"], "theme": w["theme_label"], "tone": w["tone"], "rank": w["rank"], "blurb": w["blurb"]}
    for i in range(0, len(rooms), batch):
        chunk = rooms[i:i + batch]
        payload = {"world": head, "rooms": [_room_brief(r) for r in chunk]}
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": "Write flavour for these rooms.\n" + ROOMS_MARK + json.dumps(payload)}]
        rep["calls"] += 1
        try:
            res = client.chat(msgs)
        except Exception as e:
            kind = type(e).__name__
            if kind == "LLMAuthError":
                raise FlavorInputError(f"the provider rejected the API key ({str(e)[:200]})")
            raise FlavorEnvError(f"LLM call failed: {str(e)[:300]}")
        rep["tokens"] += int((getattr(res, "usage", None) or {}).get("total", 0) or 0)
        try:
            obj = _parse(res.text)
        except Exception as e:
            rep["batch_errors"].append({"batch": i // batch, "error": f"unusable reply: {e}"[:200]})
            continue
        if rep["world_blurb"] is None and "world_blurb" in obj:
            why = _check_text(obj["world_blurb"], WORLD_MAX)
            if why:
                rep["rejected"].append({"id": "world", "field": "world_blurb", "why": why})
            else:
                rep["world_blurb"] = obj["world_blurb"].strip()
        sug = obj.get("rooms") if isinstance(obj.get("rooms"), dict) else {}
        allowed = {r["id"] for r in chunk}
        for rid, v in sorted(sug.items()):
            if rid not in allowed:
                rep["rejected"].append({"id": str(rid)[:40], "field": "room", "why": "unknown room id"})
                continue
            if not isinstance(v, dict):
                rep["rejected"].append({"id": rid, "field": "room", "why": "not an object"})
                continue
            fl = {}
            for fld, cap in (("title", TITLE_MAX), ("blurb", BLURB_MAX)):
                if fld in v:
                    why = _check_text(v[fld], cap)
                    if why:
                        rep["rejected"].append({"id": rid, "field": fld, "why": why})
                    else:
                        fl[fld] = v[fld].strip()
            if fl:
                fl["source"] = f"{rep['provider']}:{rep['model']}"
                by_id[rid]["flavor"] = fl
                rep["accepted"] += 1
    w["flavor"] = {"world_blurb": rep["world_blurb"], "provider": rep["provider"], "model": rep["model"],
                   "accepted_rooms": rep["accepted"], "rejected": len(rep["rejected"])}
    return w, rep


def strip_flavor(world):
    """The world without any flavour fields (used to prove mechanics are unchanged)."""
    w = copy.deepcopy(world)
    w.pop("flavor", None)
    for f in w["floors"]:
        for r in f["rooms"]:
            r.pop("flavor", None)
    return w
