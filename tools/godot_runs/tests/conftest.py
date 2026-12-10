import sys
from pathlib import Path

GAME = Path(__file__).resolve().parents[3]
SHARED = Path("/workspace/shared-tools/godot_headless")
if not (SHARED / "recipe_runner.py").is_file():
    SHARED = GAME.parent / "shared-tools" / "godot_headless"
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
