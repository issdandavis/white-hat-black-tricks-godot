import json
import shutil
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))
SAMPLE = TOOL / "examples" / "sample_char"
HOLLIS = Path("/workspace/college-hacker-game/studio/handoff/gamer-grok/hollis")


@pytest.fixture
def pkg(tmp_path):
    """A writable copy of the sample package."""
    dst = tmp_path / "pkg"
    shutil.copytree(SAMPLE, dst)
    return dst


def edit(path: Path, fn):
    d = json.loads(path.read_text(encoding="utf-8"))
    fn(d)
    path.write_text(json.dumps(d, indent=2), encoding="utf-8")


@pytest.fixture
def ctx():
    from charharness import build_context, load_package
    return build_context(load_package(SAMPLE))
