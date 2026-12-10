"""In-memory fictional filesystem. Never touches the real disk.

Ethics-as-interfaces: consent is a capability token, honesty is an accurate
return/error, accountability is a receipt (the access log).
"""
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass, field


class ConsentError(PermissionError):
    """Raised when a path is touched without a matching capability token."""


def _norm(path: str) -> str:
    parts = []
    for p in path.split("/"):
        if p in ("", "."):
            continue
        if p == "..":
            if parts:
                parts.pop()
            continue
        parts.append(p)
    return "/" + "/".join(parts)


@dataclass
class Token:
    prefix: str
    mode: str  # "r" or "rw"
    id: str = field(default_factory=lambda: secrets.token_hex(4))


class FakeFS:
    def __init__(self, files: dict[str, str] | None = None):
        self._files: dict[str, str] = {}
        self._tokens: dict[str, Token] = {}
        self.log: list[dict] = []
        for p, c in (files or {}).items():
            self._files[_norm(p)] = c

    def grant(self, prefix: str, mode: str = "r") -> Token:
        if mode not in ("r", "rw"):
            raise ValueError("mode must be 'r' or 'rw'")
        t = Token(_norm(prefix), mode)
        self._tokens[t.id] = t
        self._record("grant", t.prefix, True, t.id)
        return t

    def revoke(self, token: Token) -> None:
        self._tokens.pop(token.id, None)
        self._record("revoke", token.prefix, True, token.id)

    def _allowed(self, token: Token | None, path: str, need_write: bool) -> bool:
        if token is None or token.id not in self._tokens:
            return False
        if need_write and token.mode != "rw":
            return False
        pre = token.prefix.rstrip("/")
        return path == pre or path.startswith(pre + "/") or pre == ""

    def _record(self, op, path, ok, token_id=None):
        self.log.append({"n": len(self.log), "op": op, "path": path, "ok": ok, "token": token_id})

    def read(self, path: str, token: Token | None) -> str:
        p = _norm(path)
        ok = self._allowed(token, p, False)
        self._record("read", p, ok, token.id if token else None)
        if not ok:
            raise ConsentError(f"no consent token covers {p}")
        if p not in self._files:
            raise FileNotFoundError(p)
        return self._files[p]

    def write(self, path: str, data: str, token: Token | None) -> None:
        p = _norm(path)
        ok = self._allowed(token, p, True)
        self._record("write", p, ok, token.id if token else None)
        if not ok:
            raise ConsentError(f"no write consent for {p}")
        self._files[p] = data

    def listdir(self, path: str, token: Token | None) -> list[str]:
        p = _norm(path).rstrip("/")
        ok = self._allowed(token, p or "/", False)
        self._record("list", p or "/", ok, token.id if token else None)
        if not ok:
            raise ConsentError(f"no consent token covers {p}")
        out = set()
        for f in self._files:
            if f.startswith(p + "/"):
                out.add(f[len(p) + 1:].split("/")[0])
        return sorted(out)

    def receipt(self) -> dict:
        body = {"log": self.log}
        digest = hashlib.sha256(repr(body).encode()).hexdigest()
        return {"entries": len(self.log), "sha256": digest}


def default_jules_pc() -> FakeFS:
    return FakeFS({
        "/home/jules/notes/essay_outline.txt": "Last-bus essay: claim, evidence, hearing.\n",
        "/home/jules/labs/readme.txt": "Lab 1: the dean says the last bus runs empty. Check the logs.\n",
        "/campus/harbornet/frames/frame_0001.bin": "HN-demo",
    })
