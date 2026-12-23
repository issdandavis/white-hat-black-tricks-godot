#!/usr/bin/env python3
"""Entry point: python3 arcade_harness.py <command> ...  (same as ./arcade-test)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arcadeh.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
