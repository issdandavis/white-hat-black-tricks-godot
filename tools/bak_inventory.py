#!/usr/bin/env python3
"""Inventory every *.bak* file and folder under the game tree. Deletes nothing.

Owner is inferred from the team-board lane (see docs/TEAM_BOARD.md). Issac decides
what to keep or drop; this tool only lists.

    python3 tools/bak_inventory.py
    python3 tools/bak_inventory.py --root DIR --write tools/BAK_INVENTORY.md

Times are reported in America/Los_Angeles (PT).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
BAK_NAME = re.compile(r"\.bak(?:-.*)?$", re.IGNORECASE)
# stem.bak or stem.bak-suffix  → stem  (file or folder name)
LIVE_STEM = re.compile(r"^(?P<stem>.+)\.bak(?:-.*)?$", re.IGNORECASE)

# Most-specific path prefixes first. TEAM_BOARD is a filename rule, not a folder lane.
LANE_PREFIXES: Sequence[tuple[str, str]] = (
    ("godot_slice/", "Gamer Grok"),
    ("art-work/", "Graphy 2"),
    ("audio-work/", "MELON DIABLO"),
    ("docs/research/", "Peyton"),
    ("chapters/", "Peyton"),
    ("docs/writing/", "New Bot 1"),
)
CODET_PREFIXES: Sequence[str] = (
    "tools/hbt_checks.py.bak",
    "tests/test_hbt_checks.py.bak",
    "tools/campusos_drift.py.bak",
    "tools/bak_inventory.py.bak",
)


@dataclass
class BakEntry:
    path: str
    kind: str              # file | dir
    size: int
    mtime_iso: str         # e.g. 2026-12-05 1:38 AM PT
    mtime_epoch: float
    owner: str
    live: Optional[str]    # relative path of the matching live file/dir, or None


def is_bak_name(name: str) -> bool:
    """True if the name looks like *.bak or *.bak-* (glob *.bak*)."""
    return ".bak" in name.lower() and BAK_NAME.search(name) is not None


def find_bak_entries(root: Path) -> List[Path]:
    """Return bak files and bak directories under root. Does not follow symlinks."""
    root = root.resolve()
    found: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        # Record matching directories but still walk into them in case a nested
        # entry is itself named *.bak*. Do not follow symlinks.
        keep = []
        for d in dirnames:
            p = Path(dirpath) / d
            if p.is_symlink():
                continue
            if is_bak_name(d):
                found.append(p)
            keep.append(d)
        dirnames[:] = keep
        for name in filenames:
            p = Path(dirpath) / name
            if p.is_symlink() or not p.is_file():
                continue
            if is_bak_name(name):
                found.append(p)
    found.sort(key=lambda p: p.relative_to(root).as_posix().lower())
    return found


def infer_owner(rel: str) -> str:
    rel_posix = rel.replace("\\", "/").lstrip("./")
    base = Path(rel_posix).name
    if base.startswith("TEAM_BOARD.md") or rel_posix.startswith("docs/TEAM_BOARD.md"):
        return "Chief of Staff"
    lower = rel_posix.lower()
    for prefix, owner in LANE_PREFIXES:
        if lower.startswith(prefix.lower()):
            return owner
    for pref in CODET_PREFIXES:
        if rel_posix.startswith(pref) or lower.startswith(pref.lower()):
            return "Codet"
    return "Unknown"


def _dir_size(path: Path) -> int:
    total = 0
    for dp, dns, fns in os.walk(path, followlinks=False):
        for fn in fns:
            fp = Path(dp) / fn
            try:
                if fp.is_file() and not fp.is_symlink():
                    total += fp.stat().st_size
            except OSError:
                pass
    return total


def entry_size(path: Path) -> int:
    if path.is_dir():
        return _dir_size(path)
    return path.stat().st_size


def format_mtime(epoch: float) -> str:
    dt = datetime.fromtimestamp(epoch, PT)
    hour = dt.strftime("%I").lstrip("0") or "0"
    return dt.strftime(f"%a %b {dt.day}, %Y, {hour}:%M %p PT")


def live_candidates(bak: Path) -> List[Path]:
    """Possible live counterparts of a bak file or folder, same tree."""
    m = LIVE_STEM.match(bak.name)
    if not m:
        return []
    stem = m.group("stem")  # e.g. "00_Overview.md", "campusos", ".ART_DIRECTION"
    cands = [bak.parent / stem]
    if stem.startswith("."):
        bare = stem[1:]
        for folder in (bak.parent, bak.parent.parent):
            cands.extend([folder / bare, folder / f"{bare}.md", folder / f".{bare}"])
    return cands


def match_live(bak: Path, root: Path) -> Optional[Path]:
    for cand in live_candidates(bak):
        try:
            cand.resolve().relative_to(root.resolve())
        except (ValueError, OSError):
            continue
        if cand.exists():
            return cand
    return None


def describe(path: Path, root: Path) -> BakEntry:
    rel = path.relative_to(root).as_posix()
    st = path.stat()
    live = match_live(path, root)
    live_rel = live.relative_to(root).as_posix() if live is not None else None
    return BakEntry(
        path=rel,
        kind="dir" if path.is_dir() else "file",
        size=entry_size(path),
        mtime_iso=format_mtime(st.st_mtime),
        mtime_epoch=st.st_mtime,
        owner=infer_owner(rel),
        live=live_rel,
    )


def inventory(root: Path) -> List[BakEntry]:
    return [describe(p, root) for p in find_bak_entries(root)]


def _fmt_size(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KiB"
    return f"{n / (1024 * 1024):.1f} MiB"


def format_markdown(entries: List[BakEntry], *, root_label: str = "college-hacker-game") -> str:
    by_owner: Dict[str, List[BakEntry]] = {}
    for e in entries:
        by_owner.setdefault(e.owner, []).append(e)
    # Stable owner order: board lanes, then Codet, then Unknown, then any stray
    order = ["Gamer Grok", "Graphy 2", "MELON DIABLO", "Peyton", "New Bot 1",
             "Chief of Staff", "Codet", "Unknown"]
    for o in by_owner:
        if o not in order:
            order.append(o)
    lines: List[str] = []
    A = lines.append
    A("# Backup inventory")
    A("")
    A(f"Every `*.bak*` file and folder under `{root_label}`. **Nothing in this list was deleted.**")
    A("Issac decides later what to keep or drop. Owner is inferred from the team-board lane")
    A("(`docs/TEAM_BOARD.md`); when that is unclear the owner is listed as Unknown.")
    A("")
    A(f"Generated {format_mtime(datetime.now(PT).timestamp())}. Times are America/Los_Angeles (PT).")
    A("Folder sizes are the sum of files inside. “Live file” is the matching un-backed-up path, if it exists.")
    A("")
    A("## Totals by owner")
    A("")
    A("| Owner | Items | Files | Folders | Total size |")
    A("|---|---:|---:|---:|---:|")
    for owner in order:
        group = by_owner.get(owner, [])
        if not group:
            continue
        files = sum(1 for e in group if e.kind == "file")
        dirs = sum(1 for e in group if e.kind == "dir")
        size = sum(e.size for e in group)
        A(f"| {owner} | {len(group)} | {files} | {dirs} | {_fmt_size(size)} |")
    A(f"| **All** | **{len(entries)}** | **{sum(1 for e in entries if e.kind == 'file')}** | "
      f"**{sum(1 for e in entries if e.kind == 'dir')}** | **{_fmt_size(sum(e.size for e in entries))}** |")
    A("")
    for owner in order:
        group = by_owner.get(owner, [])
        if not group:
            continue
        A(f"## {owner}")
        A("")
        A("| Path | Kind | Size | Modified (PT) | Live file |")
        A("|---|---|---:|---|---|")
        for e in group:
            live = f"`{e.live}`" if e.live else "*(none found)*"
            A(f"| `{e.path}` | {e.kind} | {_fmt_size(e.size)} | {e.mtime_iso} | {live} |")
        A("")
    A("## Notes")
    A("")
    A("- A bak folder (`tools/campusos.bak-*`) is listed as one row; files inside it are not listed unless their own names contain `.bak`.")
    A("- Lane rules: `godot_slice/` Gamer Grok; `art-work/` Graphy 2; `audio-work/` MELON DIABLO; `docs/research/` and `Chapters/` Peyton; `docs/writing/` New Bot 1; `TEAM_BOARD.md.bak*` Chief of Staff; Codet's `hbt_checks` / drift / inventory backups (`.bak-2026-12-05*`) Codet; anything else Unknown.")
    A("- Unreal kit backups at the repo root (`README.md.bak-*`, `Content/`, `Source/`) have no lane on the board, so they are Unknown.")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="bak_inventory", description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=None)
    ap.add_argument("--write", help="write the markdown inventory to this path (relative to root if not absolute)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve() if a.root else Path(__file__).resolve().parents[1]
    if not root.is_dir():
        print(f"bak_inventory: error: root not found: {root}", file=sys.stderr)
        return 2
    entries = inventory(root)
    if a.write:
        dest = Path(a.write) if Path(a.write).is_absolute() else root / a.write
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(format_markdown(entries, root_label=root.name), encoding="utf-8")
        print(f"wrote {dest} ({len(entries)} entries)", file=sys.stderr)
    if a.json:
        print(json.dumps([asdict(e) for e in entries], indent=2))
    elif not a.write:
        print(format_markdown(entries, root_label=root.name), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
