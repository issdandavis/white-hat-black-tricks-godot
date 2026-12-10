"""Adapter used by scripts/audit.py: run player code through the same sandbox
entry point as tests/probes.py (ASTRunner().run), return printed output, and
raise on any rejection.
"""
from campusos.sandbox import ASTRunner


class SandboxRejected(Exception):
    """Raised when the sandbox rejects the program (forbidden / limit / runtime / syntax)."""


def run(code: str) -> str:
    result = ASTRunner().run(code)
    if not result.ok or result.error:
        err = result.error or {}
        kind = err.get("kind") or "error"
        msg = err.get("message") or "rejected"
        line = err.get("line")
        loc = f" (line {line})" if line else ""
        raise SandboxRejected(f"[{kind}] {msg}{loc}")
    return result.stdout
