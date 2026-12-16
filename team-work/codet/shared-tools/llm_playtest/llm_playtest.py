#!/usr/bin/env python3
"""llm_playtest: cloud-LLM playtester for White Hat, Black Tricks (wbt-agent/1). See README.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llmplay.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
