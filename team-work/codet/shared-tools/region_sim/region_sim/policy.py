"""Pluggable decision policies for terrain and city agents.

Every agent decision is a pick among scored options: [{"id", "summary", "score", ...}].
- RulePolicy (default): the highest score wins (first option on ties). Fully deterministic.
- LLMPolicy: asks a chat model (llm_playtest provider presets: grok, hf, openrouter, together, fireworks,
  groq, local, or the offline ``mock``) to pick one option id. Invalid replies get one repair prompt, then
  the rule pick is used and counted as a fallback. API keys are read by llm_playtest's resolver from the
  environment and are never printed, logged or written to reports.
"""
import json
import os
import re
import sys

from .errors import BadInput, EnvError

LLM_PLAYTEST_DIR = os.environ.get("REGION_SIM_LLM_PLAYTEST",
                                  os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
                                      os.path.abspath(__file__)))), "llm_playtest"))

ROLE_GOALS = {
    "ridge_shaper": "Shape the mountain ranges behind the harbor (Pacific Northwest: forested ridges, a snowy peak).",
    "rain_eroder": "Decide how hard rain erodes the slopes (more erosion = carved gullies, softer hills).",
    "lake_keeper": "Decide which closed basins stay lakes (lakes are scenic, but cost buildable land).",
    "river_carver": "Decide how dense the creek/river network is (rivers give towns water, farms and bridges).",
    "forest_warden": "Decide how much valley and slope woodland grows (logging towns need forest).",
    "site_scout": "Pick where a settlement is founded. Respect its kind (harbor, big city, crossroads, river town...).",
    "highway_dept": "Pick the highway routes that tie the satellite towns back to the main city.",
    "street_layout": "Pick a street layout style for a settlement that matches its character.",
    "branch_engineer": "Choose the side-road plan for one highway link between towns: follow the measured corridor mix, timber country, rural homes, or scenic lakes and trails.",
    "mayor": "Grow your settlement: zone the block that best answers today's demand and keeps people happy.",
    "road_engineer": "Fix traffic and open land: upgrade congested streets or extend streets into new land.",
}

SYSTEM_PROMPT = (
    "You are a planning agent inside a city-and-region builder for the video game White Hat, Black Tricks "
    "(a Pacific Northwest harbor college town, a big city upriver, and small satellite towns). "
    "You will get your role, your goal, the current context and a list of options with a helper score "
    "(higher = the rule-based planner likes it more; you may disagree for a good, in-character reason). "
    "Pick exactly ONE option. Reply with ONE JSON object and nothing else: "
    '{"choice": "<option id>", "reason": "<at most 20 words>"}'
)


class RulePolicy:
    name = "rule"

    def __init__(self):
        self.stats = {"decisions": 0}

    def describe(self):
        return {"policy": "rule"}

    def choose(self, role, context, options):
        if not options:
            raise BadInput(f"{role}: no options to choose from")
        self.stats["decisions"] += 1
        best = options[0]
        for o in options[1:]:
            if o["score"] > best["score"]:
                best = o
        return {"choice": best["id"], "reason": f"highest score {best['score']:.2f}", "source": "rule"}


def _extract_json(text):
    t = (text or "").strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", t, re.S)
    if m:
        t = m.group(1)
    start = t.find("{")
    if start < 0:
        return None
    depth = 0
    for k in range(start, len(t)):
        if t[k] == "{":
            depth += 1
        elif t[k] == "}":
            depth -= 1
            if depth == 0:
                try:
                    v = json.loads(t[start:k + 1])
                    return v if isinstance(v, dict) else None
                except ValueError:
                    return None
    return None


class _Totals:
    def __init__(self):
        self.calls = 0
        self.total_tokens = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.errors = 0


class _Res:
    def __init__(self, text, usage=None):
        self.text = text
        self.usage = usage or {"prompt": 0, "completion": 0, "total": 0}


class MockChat:
    """Offline deterministic chat model. Scenarios:
    best (pick the top score), contrarian (pick the lowest score), hash (stable pseudo-random pick),
    malformed (prose, never JSON -> fallbacks), bad-id (valid JSON but an unknown id), fenced (```json ...```)."""
    SCENARIOS = ("best", "contrarian", "hash", "malformed", "bad-id", "fenced")

    def __init__(self, scenario="hash"):
        if scenario not in self.SCENARIOS:
            raise BadInput(f"unknown mock scenario {scenario!r}; choose from {', '.join(self.SCENARIOS)}")
        self.scenario = scenario
        self.model = f"mock-{scenario}"
        self.totals = _Totals()

    def describe(self):
        return {"base_url": "mock://offline", "model": self.model}

    def chat(self, messages):
        self.totals.calls += 1
        self.totals.total_tokens += 100
        user = json.loads(messages[-1]["content"]) if messages[-1]["content"].startswith("{") else {}
        opts = user.get("options") or []
        if self.scenario == "malformed" or not opts:
            return _Res("I think the second one looks nice, honestly.")
        if self.scenario == "bad-id":
            return _Res(json.dumps({"choice": "no_such_option", "reason": "mock"}))
        if self.scenario == "best":
            pick = max(opts, key=lambda o: o["score"])
        elif self.scenario == "contrarian":
            pick = min(opts, key=lambda o: o["score"])
        else:
            key = json.dumps([user.get("role"), user.get("day"), [o["id"] for o in opts]], sort_keys=True)
            h = 0
            for ch in key:
                h = (h * 131 + ord(ch)) % 1000003
            pick = opts[h % len(opts)]
        body = json.dumps({"choice": pick["id"], "reason": f"mock {self.scenario} pick"})
        if self.scenario == "fenced":
            body = "Sure!\n```json\n" + body + "\n```"
        return _Res(body)


class LLMPolicy:
    name = "llm"

    def __init__(self, client, roles=None, max_calls=60, provider_info=None):
        self.client = client
        self.roles = set(roles) if roles else None
        self.max_calls = int(max_calls)
        self.rule = RulePolicy()
        self.provider_info = provider_info or {}
        self.disabled = ""
        self.stats = {"decisions": 0, "llm": 0, "fallback": 0, "rule_only_role": 0, "budget": 0,
                      "repairs": 0, "errors": 0}

    def describe(self):
        d = {"policy": "llm", "max_calls": self.max_calls, "roles": sorted(self.roles) if self.roles else "all"}
        d.update(self.provider_info)
        return d

    def _ask(self, messages):
        res = self.client.chat(messages)
        return res.text

    def choose(self, role, context, options):
        if not options:
            raise BadInput(f"{role}: no options to choose from")
        self.stats["decisions"] += 1
        base_role = role.split(":")[0]
        if self.roles is not None and base_role not in self.roles:
            self.stats["rule_only_role"] += 1
            return self.rule.choose(role, context, options)
        if self.disabled:
            self.stats["fallback"] += 1
            d = self.rule.choose(role, context, options)
            d.update(source="fallback", reason=f"llm disabled ({self.disabled}); " + d["reason"])
            return d
        if self.client.totals.calls >= self.max_calls:
            self.stats["budget"] += 1
            d = self.rule.choose(role, context, options)
            d.update(source="rule_budget")
            return d
        ids = [o["id"] for o in options]
        payload = {"role": role, "goal": ROLE_GOALS.get(base_role, ""), "day": context.get("day", 0),
                   "context": context,
                   "options": [{"id": o["id"], "summary": o.get("summary", ""), "score": round(o["score"], 3)}
                               for o in options]}
        messages = [{"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": json.dumps(payload, sort_keys=True)}]
        for attempt in range(2):
            try:
                text = self._ask(messages)
            except Exception as e:  # noqa: BLE001 - any provider failure falls back, never crashes the sim
                self.stats["errors"] += 1
                kind = type(e).__name__
                if "Auth" in kind:
                    self.disabled = "auth failed (check the key env var)"
                elif self.stats["errors"] >= 3:
                    self.disabled = "3 provider errors"
                break
            obj = _extract_json(text)
            if obj and obj.get("choice") in ids:
                self.stats["llm"] += 1
                reason = str(obj.get("reason", ""))[:160]
                return {"choice": obj["choice"], "reason": reason, "source": "llm"}
            if attempt == 0:
                self.stats["repairs"] += 1
                messages = messages + [{"role": "assistant", "content": (text or "")[:400]},
                                       {"role": "user", "content": "That was not usable. Reply with ONE JSON object "
                                        '{"choice": one of ' + json.dumps(ids) + ', "reason": "..."} and nothing else.'}]
        self.stats["fallback"] += 1
        d = self.rule.choose(role, context, options)
        d.update(source="fallback", reason="llm reply unusable; " + d["reason"])
        return d

    def usage(self):
        t = self.client.totals
        return {"calls": t.calls, "total_tokens": getattr(t, "total_tokens", 0), "errors": getattr(t, "errors", 0)}


def _import_llmplay():
    if not os.path.isdir(LLM_PLAYTEST_DIR):
        raise EnvError(f"llm_playtest not found at {LLM_PLAYTEST_DIR} (needed for --policy llm with a real provider)")
    if LLM_PLAYTEST_DIR not in sys.path:
        sys.path.insert(0, LLM_PLAYTEST_DIR)
    try:
        from llmplay import providers, client  # noqa: F401
    except Exception as e:  # noqa: BLE001
        raise EnvError(f"cannot import llm_playtest's llmplay package: {type(e).__name__}") from None
    return providers, client


def make_policy(policy="rule", provider="mock", model=None, base_url=None, key_env=None, api_key_file=None,
                mock_scenario="hash", roles=None, max_calls=60, timeout=60.0, env=None):
    if policy == "rule":
        return RulePolicy()
    if policy != "llm":
        raise BadInput(f"unknown policy {policy!r}; use rule or llm")
    if provider == "mock":
        return LLMPolicy(MockChat(mock_scenario), roles=roles, max_calls=max_calls,
                         provider_info={"provider": "mock", "model": f"mock-{mock_scenario}"})
    providers, client = _import_llmplay()
    try:
        res = providers.resolve(provider, model=model, base_url=base_url, key_env=key_env,
                                api_key_file=api_key_file, env=env)
    except providers.ProviderError as e:
        raise BadInput(str(e)) from None
    p = res.provider
    cl = client.ChatClient(res.base_url, res.api_key, res.model, timeout=timeout, max_retries=2,
                           json_mode=p.json_mode, temperature=0.3, max_tokens=200)
    return LLMPolicy(cl, roles=roles, max_calls=max_calls, provider_info=res.public())
