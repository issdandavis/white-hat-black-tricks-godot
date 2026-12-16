"""OpenAI-compatible chat-completions client on urllib (no dependencies).

* timeout per request, retry with exponential backoff on 429 / 5xx / network errors (honours Retry-After, capped)
* latency + token accounting
* the API key only lives in the Authorization header; every error string is scrubbed of it
* ``opener`` / ``sleep`` are injectable so tests never touch the network
"""
from __future__ import annotations

import json
import random
import re
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from . import __version__

RETRY_STATUS = {408, 409, 425, 429, 500, 502, 503, 504, 520, 522, 524}


class LLMError(Exception):
    def __init__(self, message: str, kind: str = "error", status: Optional[int] = None, attempts: int = 1):
        super().__init__(message)
        self.kind, self.status, self.attempts = kind, status, attempts


class LLMAuthError(LLMError):
    """401/403: never retried."""


@dataclass
class ChatResult:
    text: str
    usage: Dict[str, int] = field(default_factory=lambda: {"prompt": 0, "completion": 0, "total": 0})
    latency_s: float = 0.0
    attempts: int = 1
    model: str = ""
    finish_reason: str = ""


@dataclass
class Totals:
    calls: int = 0
    retries: int = 0
    errors: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    latencies: List[float] = field(default_factory=list)


def scrub(text: str, secret: str) -> str:
    out = str(text)
    if secret and len(secret) >= 4:
        out = out.replace(secret, "***")
    return re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._\-]{8,}", r"\1***", out)


class ChatClient:
    def __init__(self, base_url: str, api_key: str, model: str, *, timeout: float = 60.0, max_retries: int = 3,
                 backoff: float = 1.0, max_backoff: float = 20.0, json_mode: bool = False, temperature: float = 0.2,
                 max_tokens: int = 700, extra_body: Optional[Dict[str, Any]] = None,
                 opener: Optional[Callable[..., Any]] = None, sleep: Callable[[float], None] = time.sleep,
                 clock: Callable[[], float] = time.monotonic):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._key = api_key or ""
        self.timeout, self.max_retries, self.backoff, self.max_backoff = float(timeout), int(max_retries), float(backoff), float(max_backoff)
        self.json_mode = bool(json_mode)
        self.temperature, self.max_tokens = temperature, int(max_tokens)
        self.extra_body = dict(extra_body or {})
        self._open = opener or urllib.request.urlopen
        self._sleep, self._clock = sleep, clock
        self.totals = Totals()
        self.name = "chat"

    def __repr__(self) -> str:       # never includes the key
        return f"ChatClient(base_url={self.base_url!r}, model={self.model!r})"

    # ------------------------------------------------------------ payload
    def build_payload(self, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        body: Dict[str, Any] = {"model": self.model, "messages": messages, "temperature": self.temperature,
                                "max_tokens": self.max_tokens, "stream": False}
        if self.json_mode:
            body["response_format"] = {"type": "json_object"}
        body.update(self.extra_body)
        return body

    def _request(self, payload: Dict[str, Any]) -> urllib.request.Request:
        headers = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": f"llm-playtest/{__version__}"}
        if self._key:
            headers["Authorization"] = "Bearer " + self._key
        return urllib.request.Request(self.base_url + "/chat/completions", data=json.dumps(payload).encode("utf-8"),
                                      headers=headers, method="POST")

    # ------------------------------------------------------------ call
    def chat(self, messages: List[Dict[str, Any]]) -> ChatResult:
        payload = self.build_payload(messages)
        attempts = 0
        t_start = self._clock()
        last: Optional[LLMError] = None
        dropped_json_mode = False
        while True:
            attempts += 1
            try:
                status, body, headers = self._once(payload)
            except LLMError as e:           # network-level
                last = LLMError(e.args[0], e.kind, e.status, attempts)
                status, body, headers = None, "", {}
            if status is not None and 200 <= status < 300:
                res = self._parse(body, attempts, self._clock() - t_start)
                self._account(res, attempts)
                return res
            if status is not None:
                msg = scrub(self._error_text(body), self._key)[:300]
                if status in (401, 403):
                    self.totals.errors += 1
                    raise LLMAuthError(f"HTTP {status}: {msg}", "auth", status, attempts)
                if status == 400 and self.json_mode and not dropped_json_mode and re.search(r"response_format|json_object|json mode", msg, re.I):
                    dropped_json_mode = True
                    self.json_mode = False
                    payload.pop("response_format", None)
                    attempts -= 1
                    continue
                last = LLMError(f"HTTP {status}: {msg}", "rate_limit" if status == 429 else ("server" if status >= 500 else "http"), status, attempts)
                if status not in RETRY_STATUS:
                    self.totals.errors += 1
                    raise last
            if attempts > self.max_retries:
                self.totals.errors += 1
                self.totals.retries += attempts - 1
                assert last is not None
                raise LLMError(f"gave up after {attempts} attempts: {last}", last.kind, last.status, attempts)
            self._sleep(self._delay(attempts, headers))

    def _delay(self, attempt: int, headers: Dict[str, str]) -> float:
        ra = headers.get("retry-after") or headers.get("Retry-After")
        if ra:
            try:
                return min(max(float(ra), 0.0), self.max_backoff)
            except ValueError:
                pass
        return min(self.backoff * (2 ** (attempt - 1)) * (1 + 0.1 * random.random()), self.max_backoff)

    def _once(self, payload: Dict[str, Any]):
        req = self._request(payload)
        try:
            resp = self._open(req, timeout=self.timeout)
            try:
                raw = resp.read()
                status = getattr(resp, "status", None) or resp.getcode()
                hdrs = {k.lower(): v for k, v in dict(getattr(resp, "headers", {}) or {}).items()}
            finally:
                close = getattr(resp, "close", None)
                if close:
                    close()
            return int(status), raw.decode("utf-8", "replace"), hdrs
        except urllib.error.HTTPError as e:
            try:
                raw = e.read().decode("utf-8", "replace")
            except Exception:       # noqa: BLE001
                raw = ""
            return int(e.code), raw, {k.lower(): v for k, v in dict(e.headers or {}).items()}
        except (socket.timeout, TimeoutError):
            raise LLMError(f"timeout after {self.timeout:g}s", "timeout")
        except urllib.error.URLError as e:
            raise LLMError(scrub(f"network error: {e.reason}", self._key), "network")
        except (ConnectionError, OSError) as e:
            raise LLMError(scrub(f"network error: {e}", self._key), "network")

    @staticmethod
    def _error_text(body: str) -> str:
        try:
            d = json.loads(body)
            e = d.get("error", d) if isinstance(d, dict) else d
            if isinstance(e, dict):
                return str(e.get("message") or e)
            return str(e)
        except (ValueError, AttributeError):
            return body.strip()

    def _parse(self, body: str, attempts: int, latency: float) -> ChatResult:
        try:
            d = json.loads(body)
            ch = d["choices"][0]
            content = ch["message"].get("content")
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            self.totals.errors += 1
            raise LLMError("response was not a chat completion (no choices[0].message)", "bad_response", 200, attempts)
        if isinstance(content, list):
            content = "".join(str(b.get("text", "")) for b in content if isinstance(b, dict))
        if not isinstance(content, str) or not content.strip():
            self.totals.errors += 1
            raise LLMError("empty completion", "bad_response", 200, attempts)
        u = d.get("usage") or {}
        pt, ct = int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0)
        usage = {"prompt": pt, "completion": ct, "total": int(u.get("total_tokens") or (pt + ct))}
        return ChatResult(content, usage, latency, attempts, str(d.get("model") or self.model), str(ch.get("finish_reason") or ""))

    def _account(self, res: ChatResult, attempts: int) -> None:
        t = self.totals
        t.calls += 1
        t.retries += attempts - 1
        t.prompt_tokens += res.usage["prompt"]
        t.completion_tokens += res.usage["completion"]
        t.total_tokens += res.usage["total"]
        t.latencies.append(res.latency_s)

    def describe(self) -> Dict[str, Any]:
        return {"base_url": self.base_url, "model": self.model}
