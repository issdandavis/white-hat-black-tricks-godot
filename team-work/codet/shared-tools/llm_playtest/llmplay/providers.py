"""Provider presets for OpenAI-compatible chat endpoints, plus the offline ``mock`` backend.

API keys are read from the environment (or a key file) and are never printed, logged or put in a report.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Mapping, Optional


class ProviderError(Exception):
    """Bad provider name / missing key / missing model (CLI exit code 2)."""


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    key_env: str
    default_model: str
    vision_model: str = ""           # a model known to accept image_url blocks (suggestion; override with --model)
    json_mode: bool = False          # send response_format={"type":"json_object"} (auto-dropped if the host rejects it)
    needs_key: bool = True
    offline: bool = False
    notes: str = ""


PRESETS: Dict[str, Provider] = {p.name: p for p in [
    Provider("grok", "https://api.x.ai/v1", "XAI_API_KEY", "grok-4-1-fast-non-reasoning",
             vision_model="grok-4-1-fast-non-reasoning", json_mode=True,
             notes="xAI Grok. Fast, multimodal, cheap; use --model grok-4-1-fast-reasoning (or any id from your xAI console) to think harder."),
    Provider("hf", "https://router.huggingface.co/v1", "HF_TOKEN", "meta-llama/Llama-3.3-70B-Instruct",
             vision_model="Qwen/Qwen2.5-VL-72B-Instruct",
             notes="Hugging Face Inference Providers router. Append :provider to pin one, e.g. Qwen/Qwen3-32B:cerebras."),
    Provider("openrouter", "https://openrouter.ai/api/v1", "OPENROUTER_API_KEY", "meta-llama/llama-3.3-70b-instruct",
             vision_model="qwen/qwen2.5-vl-72b-instruct", json_mode=True, notes="Many open-source models behind one key."),
    Provider("together", "https://api.together.xyz/v1", "TOGETHER_API_KEY", "meta-llama/Llama-3.3-70B-Instruct-Turbo",
             vision_model="Qwen/Qwen2.5-VL-72B-Instruct", json_mode=True),
    Provider("fireworks", "https://api.fireworks.ai/inference/v1", "FIREWORKS_API_KEY",
             "accounts/fireworks/models/llama-v3p3-70b-instruct",
             vision_model="accounts/fireworks/models/qwen2p5-vl-32b-instruct", json_mode=True),
    Provider("groq", "https://api.groq.com/openai/v1", "GROQ_API_KEY", "llama-3.3-70b-versatile",
             vision_model="meta-llama/llama-4-scout-17b-16e-instruct", json_mode=True, notes="Very low latency."),
    Provider("local", "http://127.0.0.1:8000/v1", "LOCAL_LLM_API_KEY", "", needs_key=False,
             notes="Any OpenAI-compatible server (vLLM, Ollama at http://127.0.0.1:11434/v1, llama.cpp). --model is required."),
    Provider("mock", "mock://offline", "", "mock-playtester", needs_key=False, offline=True,
             notes="Deterministic offline backend for CI/pytest: --mock-scenario explore|stuck|loop|malformed|bug|llm-error|plan."),
]}

KEY_ENVS = ["XAI_API_KEY", "HF_TOKEN", "OPENROUTER_API_KEY", "TOGETHER_API_KEY", "FIREWORKS_API_KEY", "GROQ_API_KEY"]


@dataclass
class Resolved:
    provider: Provider
    base_url: str
    model: str
    api_key: str = field(default="", repr=False)    # never shown: repr=False, and report code never reads it
    key_source: str = ""                             # env var NAME or file path, never the value

    def public(self) -> dict:
        return {"provider": self.provider.name, "base_url": self.base_url, "model": self.model,
                "key_source": self.key_source or ("none" if not self.provider.needs_key else "")}


def key_status(env: Optional[Mapping[str, str]] = None) -> Dict[str, str]:
    """{ENV_NAME: 'set'|'unset'}: presence only, values are never read into the result."""
    env = os.environ if env is None else env
    return {k: ("set" if str(env.get(k, "")).strip() else "unset") for k in KEY_ENVS}


def resolve(name: str, *, model: Optional[str] = None, base_url: Optional[str] = None, key_env: Optional[str] = None,
            api_key_file: Optional[str] = None, vision: bool = False, env: Optional[Mapping[str, str]] = None) -> Resolved:
    env = os.environ if env is None else env
    if name not in PRESETS:
        raise ProviderError(f"unknown provider {name!r}; choose one of: {', '.join(sorted(PRESETS))}")
    p = PRESETS[name]
    url = (base_url or p.base_url).rstrip("/")
    if not p.offline and not url.startswith(("http://", "https://")):
        raise ProviderError(f"--base-url must start with http:// or https:// (got {url[:40]!r})")
    mdl = model or (p.vision_model if vision and p.vision_model else p.default_model)
    if not mdl:
        raise ProviderError(f"provider {name!r} needs --model (no default)")
    key, src = "", ""
    if not p.offline:
        if api_key_file:
            fp = Path(api_key_file)
            if not fp.is_file():
                raise ProviderError(f"--api-key-file {api_key_file!r} not found")
            key, src = fp.read_text(encoding="utf-8").strip(), str(fp)
        else:
            var = key_env or p.key_env
            key, src = str(env.get(var, "")).strip(), var
        if not key and p.needs_key:
            raise ProviderError(f"no API key for provider {name!r}: set the environment variable {src or p.key_env} "
                                f"(or pass --api-key-file / --key-env); values are never printed")
        if not url.startswith("https://") and p.needs_key and not _is_loopback(url):
            raise ProviderError("refusing to send an API key over plain http to a non-loopback host; use https")
    return Resolved(p, url, mdl, key, src)


def _is_loopback(url: str) -> bool:
    from urllib.parse import urlparse
    h = (urlparse(url).hostname or "").lower()
    return h in ("localhost", "127.0.0.1", "::1")
