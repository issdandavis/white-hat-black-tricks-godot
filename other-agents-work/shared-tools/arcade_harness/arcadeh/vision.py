"""Vision backends for the paused-frame rubric.

offline  - no model; only the programmatic pixel metrics run (CI default).
mock     - deterministic stand-in model for pytest/CI (scenarios: agree | blind | contrarian).
grok, hf, openrouter, together, fireworks, groq, local - any OpenAI-compatible chat endpoint that accepts
           image_url blocks. Keys come from the environment (same names as llm_playtest: XAI_API_KEY, HF_TOKEN, ...)
           and are never printed, logged or written to a report; error text is scrubbed of the key.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

PRESETS: Dict[str, Dict[str, Any]] = {
    "grok": {"base_url": "https://api.x.ai/v1", "key_env": "XAI_API_KEY", "model": "grok-4-1-fast-non-reasoning", "json_mode": True},
    "hf": {"base_url": "https://router.huggingface.co/v1", "key_env": "HF_TOKEN", "model": "Qwen/Qwen2.5-VL-72B-Instruct", "json_mode": False},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_env": "OPENROUTER_API_KEY", "model": "qwen/qwen2.5-vl-72b-instruct", "json_mode": True},
    "together": {"base_url": "https://api.together.xyz/v1", "key_env": "TOGETHER_API_KEY", "model": "Qwen/Qwen2.5-VL-72B-Instruct", "json_mode": True},
    "fireworks": {"base_url": "https://api.fireworks.ai/inference/v1", "key_env": "FIREWORKS_API_KEY",
                  "model": "accounts/fireworks/models/qwen2p5-vl-32b-instruct", "json_mode": True},
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_env": "GROQ_API_KEY", "model": "meta-llama/llama-4-scout-17b-16e-instruct", "json_mode": True},
    "local": {"base_url": "http://127.0.0.1:8000/v1", "key_env": "LOCAL_LLM_API_KEY", "model": "", "json_mode": False, "needs_key": False},
}
OFFLINE = ("offline", "mock")


class VisionError(Exception):
    """Bad backend / missing key / unusable response."""


def scrub(text: str, key: str) -> str:
    if key and key in text:
        text = text.replace(key, "***")
    return re.sub(r"(xai-|hf_|sk-)[A-Za-z0-9_\-]{8,}", r"\1***", text)


def img_b64(img) -> str:
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


def parse_json_reply(text: str) -> Dict[str, Any]:
    t = text.strip()
    m = re.search(r"\{.*\}", t, re.S)
    if not m:
        raise VisionError("model reply had no JSON object")
    try:
        d = json.loads(m.group(0))
    except ValueError as e:
        raise VisionError(f"model reply JSON invalid: {e}")
    if not isinstance(d, dict):
        raise VisionError("model reply JSON is not an object")
    return d


@dataclass
class Budget:
    max_calls: int = 10
    calls: int = 0
    skipped: int = 0

    def take(self) -> bool:
        if self.calls >= self.max_calls:
            self.skipped += 1
            return False
        self.calls += 1
        return True


class VisionBackend:
    name = "offline"
    model = ""

    def __init__(self, budget: Optional[Budget] = None) -> None:
        self.budget = budget or Budget()
        self.latencies: List[float] = []
        self.errors: List[str] = []

    def ask(self, item: str, prompt: str, images: List[Any], hint: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def public(self) -> Dict[str, Any]:
        return {"backend": self.name, "model": self.model, "calls": self.budget.calls, "max_calls": self.budget.max_calls,
                "skipped_over_budget": self.budget.skipped, "errors": list(self.errors)}


class MockVision(VisionBackend):
    """Deterministic fake critic. 'agree' answers like a careful viewer would (from the pixel-metric hint)."""
    name = "mock"

    def __init__(self, scenario: str = "agree", budget: Optional[Budget] = None) -> None:
        super().__init__(budget)
        if scenario not in ("agree", "blind", "contrarian"):
            raise VisionError(f"unknown mock scenario {scenario!r}")
        self.scenario = scenario
        self.model = f"mock-{scenario}"

    def ask(self, item, prompt, images, hint):
        if not self.budget.take():
            return None
        s = self.scenario
        if item == "V1":
            return {"first_attack_frame": None if s == "blind" else (hint.get("detected") if s == "agree" else 0)}
        if item == "V2":
            truth = hint.get("truth", {})
            if s == "agree" and hint.get("legible"):
                return dict(truth)
            return {k: "?" for k in truth}
        if item == "V3":
            a_side = hint.get("a_side", "left")
            b_side = "right" if a_side == "left" else "left"
            if s == "agree":
                return {"prefer": a_side if hint.get("metric_pass") else b_side}
            return {"prefer": "left"} if s == "blind" else {"prefer": b_side}
        if item == "V5":
            return {"distractors": hint.get("count", 0) if s == "agree" else 9}
        return {}


class OpenAIVision(VisionBackend):
    def __init__(self, provider: str, model: Optional[str] = None, base_url: Optional[str] = None,
                 budget: Optional[Budget] = None, timeout_s: float = 60.0, env: Optional[Dict[str, str]] = None) -> None:
        super().__init__(budget)
        if provider not in PRESETS:
            raise VisionError(f"unknown vision backend {provider!r} (have: offline, mock, {', '.join(PRESETS)})")
        p = PRESETS[provider]
        env = os.environ if env is None else env
        self.name = provider
        self.base_url = (base_url or p["base_url"]).rstrip("/")
        self.model = model or p["model"]
        if not self.model:
            raise VisionError(f"--vision-model is required for {provider}")
        self._key = str(env.get(p["key_env"], "")).strip()
        self.key_env = p["key_env"]
        if p.get("needs_key", True) and not self._key:
            raise VisionError(f"{p['key_env']} is not set (needed for --vision {provider})")
        self.json_mode = bool(p.get("json_mode"))
        self.timeout_s = timeout_s

    def __repr__(self) -> str:  # never show the key
        return f"OpenAIVision({self.name!r}, model={self.model!r})"

    def ask(self, item, prompt, images, hint):
        if not self.budget.take():
            return None
        content: List[Dict[str, Any]] = [{"type": "text", "text": prompt}]
        for im in images:
            content.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," + img_b64(im)}})
        body: Dict[str, Any] = {"model": self.model, "temperature": 0.2, "max_tokens": 300,
                                "messages": [{"role": "system", "content": "You are a strict game-UI readability critic. Reply with one JSON object only."},
                                             {"role": "user", "content": content}]}
        if self.json_mode:
            body["response_format"] = {"type": "json_object"}
        headers = {"Content-Type": "application/json"}
        if self._key:
            headers["Authorization"] = "Bearer " + self._key
        t0 = time.monotonic()
        try:
            req = urllib.request.Request(self.base_url + "/chat/completions", data=json.dumps(body).encode(), headers=headers)
            with urllib.request.urlopen(req, timeout=self.timeout_s) as r:
                d = json.loads(r.read().decode())
            text = d["choices"][0]["message"]["content"]
            if isinstance(text, list):
                text = "".join(str(b.get("text", "")) for b in text if isinstance(b, dict))
            out = parse_json_reply(text)
        except urllib.error.HTTPError as e:
            msg = scrub(f"{item}: HTTP {e.code}: {e.read()[:300].decode(errors='replace')}", self._key)
            self.errors.append(msg)
            return None
        except (urllib.error.URLError, OSError, ValueError, KeyError, IndexError, TypeError, VisionError) as e:
            self.errors.append(scrub(f"{item}: {type(e).__name__}: {e}", self._key))
            return None
        finally:
            self.latencies.append(round(time.monotonic() - t0, 3))
        return out

    def public(self) -> Dict[str, Any]:
        d = super().public()
        d.update(key_source=self.key_env, base_url=self.base_url,
                 mean_latency_s=round(sum(self.latencies) / len(self.latencies), 3) if self.latencies else None)
        return d


def make_backend(name: str, *, model: Optional[str] = None, base_url: Optional[str] = None, max_calls: int = 10,
                 mock_scenario: str = "agree", env: Optional[Dict[str, str]] = None) -> Optional[VisionBackend]:
    b = Budget(max_calls=max_calls)
    if name == "offline":
        return None
    if name == "mock":
        return MockVision(mock_scenario, b)
    return OpenAIVision(name, model=model, base_url=base_url, budget=b, env=env)


def key_status(env: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    env = os.environ if env is None else env
    return {p["key_env"]: ("set" if str(env.get(p["key_env"], "")).strip() else "unset") for p in PRESETS.values()}
