"""Safe Python lab runner: AST allowlist + restricted exec in a subprocess with timeout."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from . import _runner

RUNNER = Path(__file__).with_name("_runner.py")
MARK = "@@RESULT@@"


def run_code(code: str, entry: str | None = None, args: list | None = None,
             timeout: float = 5.0) -> dict:
    """Run player code. Returns {"ok": bool, "result"|"error"/"detail", "stdout"}."""
    try:
        _runner.check_code(code)
    except _runner.PolicyError as e:
        return {"ok": False, "error": "policy", "detail": str(e)}
    payload = json.dumps({"code": code, "entry": entry, "args": args or []})
    with tempfile.TemporaryDirectory(prefix="campusos_") as cwd:
        try:
            p = subprocess.run(
                [sys.executable, "-I", "-S", str(RUNNER)], input=payload, text=True,
                capture_output=True, timeout=timeout, cwd=cwd,
                env={"PATH": os.defpath, "PYTHONIOENCODING": "utf-8"})
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "timeout", "detail": f"exceeded {timeout}s"}
    if MARK not in p.stdout:
        return {"ok": False, "error": "crash", "detail": (p.stderr or "no output")[-300:]}
    try:
        return json.loads(p.stdout.split(MARK, 1)[1])
    except json.JSONDecodeError:
        return {"ok": False, "error": "crash", "detail": "unreadable runner output"}
