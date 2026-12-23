"""character_harness: drop a character package in, get validation, seeded multi-day simulation, guardrail /
routine / needs / smart-object assertions, an AgentBridge test adapter, and a headless-Godot parity run.

See README.md. Python 3.9+, standard library only (reuses ../agentic_npc, the NPC kit).
"""
import sys
from pathlib import Path

__version__ = "1.0.0"
TOOL_DIR = Path(__file__).resolve().parents[1]
SHARED_TOOLS = TOOL_DIR.parent
NPC_KIT = SHARED_TOOLS / "agentic_npc"
if str(NPC_KIT) not in sys.path:
    sys.path.insert(0, str(NPC_KIT))

DEFAULT_GAME_ROOT = Path("/workspace/college-hacker-game")
DEFAULT_GODOT_ADDON = DEFAULT_GAME_ROOT / "tools" / "agentic_npc_godot"

PACKAGE_FORMAT = "wbt-character-package/1"
SPEC_FORMAT = "wbt-character-spec/1"
OVERLAY_FORMAT = "wbt-world-overlay/1"

from .package import (ALLOWED_LICENSES, Package, PackageError, load_package, validate_package)  # noqa: E402,F401
from .runner import (Context, Timeline, build_context, run_python)  # noqa: E402,F401
