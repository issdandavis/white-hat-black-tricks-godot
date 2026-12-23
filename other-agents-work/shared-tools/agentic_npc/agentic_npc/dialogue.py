"""Dialogue + reflection backends.

Default: ``TemplateBackend`` (offline, deterministic, uses the definition's line pools).
Optional: ``LLMBackend`` wraps ANY completion function ``fn(prompt) -> str`` you supply (local model, server, test
stub). ``CommandLLMBackend`` pipes the prompt to a local command's stdin. No provider SDKs, no keys in this package:
if your function needs a key, it reads it itself. Every LLM failure falls back to the template backend, and lines
never feed back into decisions, so swapping backends cannot change NPC behavior (only what they say).
"""
from __future__ import annotations

import re
import shlex
import subprocess
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from .rng import XorShift32

_FIELD_RE = re.compile(r"\{(name|place|partner|time)\}")


@dataclass
class LineRequest:
    npc: Dict[str, Any]           # normalized definition
    pool: str                     # e.g. "work_shift", "greet", "player_present"
    context: Dict[str, str]       # name, place, partner, time (+ anything else for LLM prompts)
    memories: List[str] = field(default_factory=list)
    fixed_line: Optional[str] = None   # e.g. a schedule entry's authored line


@dataclass
class LineResult:
    text: str
    source: str   # "template" | "schedule" | "llm" | "template_fallback"


class DialogueBackend:
    name = "base"

    def line(self, req: LineRequest, rng: XorShift32) -> Optional[LineResult]:  # pragma: no cover - interface
        raise NotImplementedError

    def reflect(self, npc: Dict[str, Any], recent: List[Dict[str, Any]], rng: XorShift32) -> Optional[str]:  # pragma: no cover
        raise NotImplementedError


def fill(template: str, ctx: Dict[str, str]) -> str:
    return _FIELD_RE.sub(lambda m: str(ctx.get(m.group(1), m.group(0))), template)


class TemplateBackend(DialogueBackend):
    name = "template"

    def __init__(self) -> None:
        self._last: Dict[str, int] = {}

    def line(self, req: LineRequest, rng: XorShift32) -> Optional[LineResult]:
        if req.fixed_line:
            return LineResult(fill(req.fixed_line, req.context), "schedule")
        pool = [ln for ln in req.npc["dialogue"]["lines"].get(req.pool, [])
                if all(f in req.context and req.context[f] for f in _FIELD_RE.findall(ln))]
        if not pool:
            return None
        i = rng.choice_index(len(pool))
        key = f"{req.npc['id']}:{req.pool}"
        if len(pool) > 1 and self._last.get(key) == i:
            i = (i + 1) % len(pool)
        self._last[key] = i
        return LineResult(fill(pool[i], req.context), "template")

    def reflect(self, npc: Dict[str, Any], recent: List[Dict[str, Any]], rng: XorShift32) -> Optional[str]:
        if not recent:
            return None
        counts: Dict[str, int] = {}
        for r in recent:
            counts[r["summary"]] = counts.get(r["summary"], 0) + 1
        top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:2]
        bits = [f"{s} ({n}x)" if n > 1 else s for s, n in top]
        pools = npc["dialogue"]["lines"].get("reflect")
        tail = ""
        if pools:
            tail = " " + fill(pools[rng.choice_index(len(pools))], {"name": npc["identity"]["display_name"]})
        return "Lately: " + "; ".join(bits) + "." + tail


def build_prompt(req: LineRequest) -> str:
    d = req.npc
    st = d["dialogue"]["style"]
    tr = d["personality"]["traits"]
    examples = d["dialogue"]["lines"].get(req.pool) or d["dialogue"]["lines"].get("idle") or []
    parts = [
        f"You write ONE short spoken line for {d['identity']['display_name']}, {d['identity']['role']}, an NPC in a playful, Fable-style comedy game.",
        f"Voice: {st['voice']}. Humor: {st['humor']}. Register: {st['register']}. At most {st['max_words']} words.",
        "Traits (0-1): " + ", ".join(f"{k} {v:.2f}" for k, v in sorted(tr.items())) + ".",
        "Rules: rated " + d["guardrails"]["content_rating"] + "; jokes punch up, never at the tired or the poor; never ask the player to follow you, "
        "never describe going to where the player is; no real-world hacking instructions; reply with the line only, no quotes or stage directions.",
    ]
    if st.get("catchphrases"):
        parts.append("Catchphrases you may echo: " + " | ".join(st["catchphrases"]))
    if st.get("taboo"):
        parts.append("Never say: " + ", ".join(st["taboo"]))
    if examples:
        parts.append("Example lines: " + " | ".join(examples[:4]))
    if req.memories:
        parts.append("On your mind: " + "; ".join(req.memories[:4]))
    ctx = ", ".join(f"{k}={v}" for k, v in sorted(req.context.items()) if v)
    parts.append(f"Situation ({req.pool}): {ctx}.")
    return "\n".join(parts)


def sanitize(text: str, npc: Dict[str, Any]) -> Optional[str]:
    if not isinstance(text, str):
        return None
    t = text.strip().splitlines()[0].strip() if text.strip() else ""
    t = t.strip().strip('"').strip("'").strip()
    if not t:
        return None
    words = t.split()
    maxw = int(npc["dialogue"]["style"]["max_words"])
    if len(words) > maxw:
        t = " ".join(words[:maxw]).rstrip(",;:") + "..."
    from .definition import contains_taboo
    if any(contains_taboo(t, b) for b in npc["dialogue"]["style"].get("taboo", [])):
        return None
    return t[:240]


class LLMBackend(DialogueBackend):
    """Wrap any ``complete(prompt) -> str``. Failures, empty output or taboo hits fall back to templates."""

    name = "llm"

    def __init__(self, complete: Callable[[str], str], fallback: Optional[DialogueBackend] = None, use_for_reflection: bool = True):
        if not callable(complete):
            raise TypeError("complete must be callable: fn(prompt: str) -> str")
        self.complete = complete
        self.fallback = fallback or TemplateBackend()
        self.use_for_reflection = use_for_reflection
        self.failures = 0

    def line(self, req: LineRequest, rng: XorShift32) -> Optional[LineResult]:
        if req.fixed_line:
            return self.fallback.line(req, rng)
        base = self.fallback.line(req, rng)   # always consume rng the same way as templates
        try:
            out = sanitize(self.complete(build_prompt(req)), req.npc)
        except Exception:  # noqa: BLE001 - any backend failure must not break the sim
            out = None
        if out:
            return LineResult(out, "llm")
        self.failures += 1
        return LineResult(base.text, "template_fallback") if base else None

    def reflect(self, npc: Dict[str, Any], recent: List[Dict[str, Any]], rng: XorShift32) -> Optional[str]:
        base = self.fallback.reflect(npc, recent, rng)
        if not self.use_for_reflection or not recent:
            return base
        prompt = (f"In one sentence (max 25 words), as {npc['identity']['display_name']}, reflect on these recent moments: "
                  + "; ".join(r["summary"] for r in recent[-8:]) + ". Reply with the sentence only.")
        try:
            out = sanitize(self.complete(prompt), npc)
        except Exception:  # noqa: BLE001
            out = None
        return out or base


class CommandLLMBackend(LLMBackend):
    """Run a local command (prompt on stdin, line on stdout), e.g. ``llama-cli -m model.gguf -n 40 --simple-io``."""

    name = "llm_cmd"

    def __init__(self, command: str, timeout: float = 20.0, **kw):
        argv = shlex.split(command) if isinstance(command, str) else list(command)
        if not argv:
            raise ValueError("empty --llm-cmd")
        self.argv = argv
        self.timeout = float(timeout)

        def run(prompt: str) -> str:
            r = subprocess.run(self.argv, input=prompt, capture_output=True, text=True, timeout=self.timeout, check=False)
            if r.returncode != 0:
                raise RuntimeError(f"llm command exited {r.returncode}")
            return r.stdout
        super().__init__(run, **kw)


def reset_backend(b: DialogueBackend) -> None:
    """Clear per-run state (anti-repeat memory) so every simulation starts identically."""
    if isinstance(b, TemplateBackend):
        b._last = {}
    fb = getattr(b, "fallback", None)
    if fb is not None:
        reset_backend(fb)
