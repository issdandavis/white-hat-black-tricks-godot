import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import bak_inventory as bi  # noqa: E402


@pytest.mark.parametrize("rel,owner", [
    ("godot_slice/foo.bak", "Gamer Grok"),
    ("art-work/research/.ART_DIRECTION.bak-before-16", "Graphy 2"),
    ("audio-work/sfx/beep.bak-2026-12-04", "MELON DIABLO"),
    ("docs/research/story_canon_conflicts.md.bak-2026-12-04", "Peyton"),
    ("Chapters/01_Arrival/00_Overview.md.bak-2026-12-04c", "Peyton"),
    ("docs/writing/00_INDEX.md.bak-2026-12-05a", "New Bot 1"),
    ("docs/TEAM_BOARD.md.bak-2026-12-05b", "Chief of Staff"),
    ("tools/hbt_checks.py.bak-2026-12-05", "Codet"),
    ("tools/hbt_checks.py.bak-2026-12-05b", "Codet"),
    ("tests/test_hbt_checks.py.bak-2026-12-05", "Codet"),
    ("README.md.bak-2026-12-04-c05", "Unknown"),
    ("Source/CollegeHacker/CHTypes.h.bak-2026-12-04-c05", "Unknown"),
    ("tools/campusos.bak-2026-12-03", "Unknown"),
    ("Content/Maps/README.md.bak-2026-12-04-c05", "Unknown"),
])
def test_infer_owner(rel, owner):
    assert bi.infer_owner(rel) == owner


def test_team_board_wins_over_date_suffix():
    # must not be classified as Codet just because the suffix is bak-2026-12-05*
    assert bi.infer_owner("docs/TEAM_BOARD.md.bak-2026-12-05a") == "Chief of Staff"
    assert bi.infer_owner("docs/writing/01_moving_day_couch.md.bak-2026-12-05a") == "New Bot 1"


def test_is_bak_name():
    assert bi.is_bak_name("foo.py.bak")
    assert bi.is_bak_name("foo.py.bak-2026-12-04c")
    assert bi.is_bak_name(".ART_DIRECTION.bak-before-16")
    assert bi.is_bak_name("campusos.bak-2026-12-03-r2")
    assert not bi.is_bak_name("backup.txt")
    assert not bi.is_bak_name("foo.py")
    assert not bi.is_bak_name("foo.bak2")  # not *.bak or *.bak-*


def test_find_and_live_match_and_markdown(tmp_path):
    (tmp_path / "docs" / "research").mkdir(parents=True)
    (tmp_path / "docs" / "writing").mkdir()
    live = tmp_path / "docs" / "research" / "note.md"
    live.write_text("live")
    bak = tmp_path / "docs" / "research" / "note.md.bak-2026-12-04"
    bak.write_text("old")
    (tmp_path / "docs" / "writing" / "scene.md.bak-2026-12-04c").write_text("w")
    # no live file for the writing bak
    (tmp_path / "tools").mkdir()
    folder = tmp_path / "tools" / "campusos.bak-2026-12-03"
    folder.mkdir()
    (folder / "sandbox.py").write_text("x" * 10)
    # live counterpart of the folder
    (tmp_path / "tools" / "campusos").mkdir()
    # Graphy-style dotted bak in a research subfolder, live file one level up
    (tmp_path / "art-work" / "research").mkdir(parents=True)
    (tmp_path / "art-work" / "ART_DIRECTION.md").write_text("guide")
    (tmp_path / "art-work" / "research" / ".ART_DIRECTION.bak-before-16").write_text("old guide")
    # a non-bak file must be ignored
    (tmp_path / "docs" / "research" / "keep.md").write_text("k")

    entries = bi.inventory(tmp_path)
    paths = {e.path: e for e in entries}
    assert set(paths) == {
        "docs/research/note.md.bak-2026-12-04",
        "docs/writing/scene.md.bak-2026-12-04c",
        "tools/campusos.bak-2026-12-03",
        "art-work/research/.ART_DIRECTION.bak-before-16",
    }
    assert paths["docs/research/note.md.bak-2026-12-04"].owner == "Peyton"
    assert paths["docs/research/note.md.bak-2026-12-04"].live == "docs/research/note.md"
    assert paths["docs/writing/scene.md.bak-2026-12-04c"].live is None
    assert paths["tools/campusos.bak-2026-12-03"].kind == "dir"
    assert paths["tools/campusos.bak-2026-12-03"].size == 10
    assert paths["tools/campusos.bak-2026-12-03"].live == "tools/campusos"
    assert paths["art-work/research/.ART_DIRECTION.bak-before-16"].owner == "Graphy 2"
    assert paths["art-work/research/.ART_DIRECTION.bak-before-16"].live == "art-work/ART_DIRECTION.md"
    assert "PT" in paths["docs/research/note.md.bak-2026-12-04"].mtime_iso

    md = bi.format_markdown(entries)
    assert md.startswith("# Backup inventory")
    assert "| Peyton |" in md and "| Graphy 2 |" in md
    assert "**Nothing in this list was deleted.**" in md
    out = tmp_path / "tools" / "BAK_INVENTORY.md"
    assert bi.main(["--root", str(tmp_path), "--write", "tools/BAK_INVENTORY.md"]) == 0
    assert out.is_file() and "Peyton" in out.read_text()


def test_cli_json(tmp_path, capsys):
    (tmp_path / "README.md.bak-2026-12-04").write_text("x")
    assert bi.main(["--root", str(tmp_path), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data[0]["owner"] == "Unknown" and data[0]["path"] == "README.md.bak-2026-12-04"
