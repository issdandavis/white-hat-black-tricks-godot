#!/usr/bin/env python3
"""Render the White Hat, Black Tricks studio index.

Walks department lanes (following symlinks, with a depth cap), skips cache
folders and large binaries, and writes STUDIO_INDEX.md and studio_index.json
next to this studio root. Safe to re-run: it only overwrites those two files.

Usage (from anywhere):

    python3 /workspace/college-hacker-game/studio/tools/render_studio.py
"""

from __future__ import annotations

import json
import os
import stat
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("America/Los_Angeles")
ZONE_LABEL = "PT (America/Los_Angeles)"

STUDIO_ROOT = Path(__file__).resolve().parent.parent
MAX_DEPTH = 5
MAX_KEY_FILES = 50
MAX_RECENT_FILES = 25
RECENT_DAYS = 7
# List the name and size of large binaries at depth 0–1 only; do not recurse into them.
LARGE_BYTES = 1_048_576  # 1 MiB
MAX_ENTRIES_SCANNED_PER_LANE = 8000

SKIP_DIR_NAMES = {
    ".godot",
    ".import",
    "node_modules",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".git",
    ".cache",
    ".mypy_cache",
    ".ruff_cache",
    ".idea",
    ".vs",
}

# Do not treat these as "key" source files even if they are small.
SKIP_FILE_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".so",
    ".o",
    ".a",
    ".dll",
    ".exe",
    ".pck",
    ".wasm",
    ".zip",
    ".7z",
    ".tar",
    ".gz",
    ".tgz",
    ".rar",
    ".iso",
    ".uid",
    ".import",
}

BINARY_SUFFIXES = SKIP_FILE_SUFFIXES | {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".exr",
    ".hdr",
    ".tif",
    ".tiff",
    ".bmp",
    ".ico",
    ".svg",  # still listed if small and shallow; filtered below for key docs
    ".wav",
    ".ogg",
    ".mp3",
    ".flac",
    ".aiff",
    ".mp4",
    ".webm",
    ".mkv",
    ".mov",
    ".glb",
    ".gltf",
    ".bin",
    ".fbx",
    ".obj",
    ".blend",
    ".kra",
    ".psd",
    ".ttf",
    ".otf",
    ".woff",
    ".woff2",
    ".ctex",
    ".res",
    ".scn",
    ".mesh",
    ".material",
}

KEY_NAMES = {
    "readme.md",
    "license",
    "license.md",
    "licenses.md",
    "copying",
    "board.md",
    "studio.md",
    "handoff.md",
    "notes.md",
    "note.md",
    "changelog.md",
}

KEY_SUFFIXES = {
    ".md",
    ".gd",
    ".py",
    ".json",
    ".jsonl",
    ".tscn",
    ".cs",
    ".txt",
    ".toml",
    ".yml",
    ".yaml",
    ".cfg",
    ".ini",
}

LANES = [
    {"id": "engine", "owner": "Gamer Grok", "path": "engine"},
    {"id": "art", "owner": "Graphy 2", "path": "art"},
    {"id": "audio", "owner": "MELON DIABLO", "path": "audio"},
    {"id": "design-research", "owner": "Peyton", "path": "design-research"},
    {"id": "lessons", "owner": "Peyton / MELON DIABLO", "path": "lessons"},
    {"id": "code", "owner": "Codet", "path": "code"},
    {"id": "builds", "owner": "Shared (laptop transfers)", "path": "builds"},
]


def now_local() -> datetime:
    return datetime.now(ZONE)


def fmt_time(ts: float | datetime) -> str:
    if isinstance(ts, datetime):
        dt = ts.astimezone(ZONE)
    else:
        dt = datetime.fromtimestamp(ts, tz=ZONE)
    # Example: Saturday, Dec 5, 2026, 3:45 PM PT (America/Los_Angeles)
    return dt.strftime("%A, %b %-d, %Y, %-I:%M %p") + f" {ZONE_LABEL}"


def rel_to_studio(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(STUDIO_ROOT.parent.resolve()))
    except Exception:
        return str(path.resolve())


def is_backup_name(name: str) -> bool:
    lower = name.lower()
    return (
        ".bak" in lower
        or lower.endswith("~")
        or lower.endswith(".orig")
        or lower.startswith(".#")
    )


def is_skipped_dir(name: str) -> bool:
    return name in SKIP_DIR_NAMES or name.startswith(".") and name not in {".", ".."}


def file_stat(path: Path) -> os.stat_result | None:
    try:
        return path.lstat()
    except OSError:
        return None


def is_large_or_binary(path: Path, st: os.stat_result) -> bool:
    if stat.S_ISLNK(st.st_mode):
        # For listings we still want the link name; size is the target later if followed.
        suffix = path.suffix.lower()
        if suffix in SKIP_FILE_SUFFIXES:
            return True
        return False
    if not stat.S_ISREG(st.st_mode):
        return False
    suffix = path.suffix.lower()
    # Split zip parts and similar
    if suffix.startswith(".part") or path.name.lower().endswith((".part000", ".part001", ".part002")):
        return True
    if suffix in SKIP_FILE_SUFFIXES:
        return True
    if st.st_size >= LARGE_BYTES:
        return True
    if suffix in BINARY_SUFFIXES and st.st_size >= 64_000:
        return True
    return False


def resolve_lane(lane_path: Path) -> tuple[Path, str | None]:
    if not lane_path.exists() and not lane_path.is_symlink():
        return lane_path, "missing"
    target = None
    if lane_path.is_symlink():
        target = os.readlink(lane_path)
    try:
        resolved = lane_path.resolve()
    except OSError:
        return lane_path, target
    return resolved, target


def walk_lane(lane_root: Path) -> dict[str, Any]:
    """Walk one lane. lane_root is the path under studio (may be a symlink)."""
    resolved, link = resolve_lane(lane_root)
    result: dict[str, Any] = {
        "lane_path": str(lane_root),
        "exists": lane_root.exists() or lane_root.is_symlink(),
        "symlink": link,
        "resolved": str(resolved) if resolved.exists() else None,
        "key_files": [],
        "recent_files": [],
        "top_entries": [],
        "skipped": {"dirs": 0, "large_or_binary": 0},
        "scanned": 0,
        "truncated": False,
        "error": None,
    }
    if not result["exists"]:
        result["error"] = "lane does not exist"
        return result
    if not resolved.exists():
        result["error"] = "broken symlink"
        return result

    # Top-level listing (do not follow extra links for the name list)
    try:
        for name in sorted(os.listdir(resolved)):
            child = resolved / name
            st = file_stat(child)
            kind = "dir" if child.is_dir() else "file"
            if child.is_symlink():
                kind = f"symlink->{os.readlink(child)}"
            size = st.st_size if st and stat.S_ISREG(st.st_mode) else None
            result["top_entries"].append({"name": name, "kind": kind, "size": size})
    except OSError as exc:
        result["error"] = str(exc)
        return result

    key_candidates: list[dict[str, Any]] = []
    recent_candidates: list[dict[str, Any]] = []
    cutoff = now_local() - timedelta(days=RECENT_DAYS)
    cutoff_ts = cutoff.timestamp()
    visited: set[str] = set()
    scanned = 0

    def consider_file(path: Path, rel: str, depth: int, st: os.stat_result) -> None:
        nonlocal scanned
        if not stat.S_ISREG(st.st_mode) and not (stat.S_ISLNK(st.st_mode) and path.exists()):
            return
        try:
            if path.is_dir():
                return
        except OSError:
            return
        name = path.name
        if is_backup_name(name):
            return
        suffix = path.suffix.lower()
        # Sidecar files from Godot: skip name listings entirely.
        if suffix in {".uid", ".import"}:
            return
        large = is_large_or_binary(path, st)
        # mtime of the file itself (not the link)
        try:
            mtime = path.stat().st_mtime
            size = path.stat().st_size
        except OSError:
            mtime = st.st_mtime
            size = st.st_size
        rec = {
            "path": rel,
            "mtime": mtime,
            "mtime_label": fmt_time(mtime),
            "size": size,
            "depth": depth,
        }
        if mtime >= cutoff_ts:
            # Recent list may include binaries (name and size only).
            recent_candidates.append(rec)
        if large:
            result["skipped"]["large_or_binary"] += 1
            # Still allow a shallow top-level large file name in key_files as a pointer.
            if depth <= 1:
                rec = dict(rec)
                rec["large"] = True
                key_candidates.append(rec)
            return
        lname = name.lower()
        is_key = (
            lname in KEY_NAMES
            or lname.startswith("readme")
            or lname.startswith("license")
            or (suffix in KEY_SUFFIXES and depth <= 3 and not large)
        )
        if is_key:
            key_candidates.append(rec)

    def walk(current: Path, rel_prefix: str, depth: int) -> None:
        nonlocal scanned
        if depth > MAX_DEPTH or scanned >= MAX_ENTRIES_SCANNED_PER_LANE:
            if scanned >= MAX_ENTRIES_SCANNED_PER_LANE:
                result["truncated"] = True
            return
        try:
            real = os.path.realpath(current)
        except OSError:
            return
        if real in visited:
            return
        visited.add(real)
        try:
            names = sorted(os.listdir(current))
        except OSError:
            return
        for name in names:
            if scanned >= MAX_ENTRIES_SCANNED_PER_LANE:
                result["truncated"] = True
                return
            child = current / name
            st = file_stat(child)
            if st is None:
                continue
            scanned += 1
            rel = name if not rel_prefix else f"{rel_prefix}/{name}"
            if stat.S_ISDIR(st.st_mode) or (stat.S_ISLNK(st.st_mode) and child.is_dir()):
                if is_skipped_dir(name):
                    result["skipped"]["dirs"] += 1
                    continue
                # Follow directory symlinks, but stay depth-capped and loop-safe.
                walk(child, rel, depth + 1)
                continue
            consider_file(child, rel, depth, st)

    walk(resolved, "", 1)
    result["scanned"] = scanned

    def sort_key_files(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        def score(item: dict[str, Any]) -> tuple:
            name = Path(item["path"]).name.lower()
            # Prefer readmes and licenses, then shallower, then name.
            prefer = 0
            if name.startswith("readme"):
                prefer = 0
            elif name.startswith("license"):
                prefer = 1
            elif name.endswith(".md"):
                prefer = 2
            elif item.get("large"):
                prefer = 8
            else:
                prefer = 4
            return (prefer, item.get("depth", 9), item["path"].lower())

        items = sorted(items, key=score)
        return items[:MAX_KEY_FILES]

    def sort_recent(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        items = sorted(items, key=lambda x: x["mtime"], reverse=True)
        return items[:MAX_RECENT_FILES]

    result["key_files"] = sort_key_files(key_candidates)
    result["recent_files"] = sort_recent(recent_candidates)
    return result


def list_handoffs() -> list[dict[str, Any]]:
    handoff_root = STUDIO_ROOT / "handoff"
    agents = ["gamer-grok", "graphy-2", "melon-diablo", "peyton", "codet"]
    rows = []
    for slug in agents:
        folder = handoff_root / slug
        done_dir = folder / "done"
        waiting: list[dict[str, Any]] = []
        done: list[str] = []
        if folder.exists():
            for name in sorted(os.listdir(folder)):
                if name in {"README.md", "done"}:
                    continue
                path = folder / name
                rec: dict[str, Any] = {"name": name}
                if path.is_symlink():
                    rec["symlink"] = os.readlink(path)
                rec["is_dir"] = path.is_dir()
                waiting.append(rec)
            if done_dir.exists():
                done = sorted(
                    n for n in os.listdir(done_dir) if n not in {".", ".."}
                )
        note_path = folder / "note.md"
        note_text = None
        if note_path.exists():
            try:
                note_text = note_path.read_text(encoding="utf-8").strip()
            except OSError:
                note_text = None
        rows.append(
            {
                "agent": slug,
                "waiting": waiting,
                "done": done,
                "note": note_text,
            }
        )
    return rows


def read_board() -> str:
    path = STUDIO_ROOT / "BOARD.md"
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def human_size(n: int | None) -> str:
    if n is None:
        return ""
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KiB"
    if n < 1024 * 1024 * 1024:
        return f"{n / (1024 * 1024):.1f} MiB"
    return f"{n / (1024 * 1024 * 1024):.2f} GiB"


def render_markdown(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# White Hat, Black Tricks — Studio Index")
    lines.append("")
    lines.append(
        "Generated file. Do not edit by hand; re-run the renderer instead:"
    )
    lines.append("")
    lines.append("```bash")
    lines.append("python3 /workspace/college-hacker-game/studio/tools/render_studio.py")
    lines.append("```")
    lines.append("")
    lines.append(f"Rendered: {payload['rendered_at']}")
    lines.append("")
    lines.append("The studio root is `/workspace/college-hacker-game/studio/`.")
    lines.append("Lanes are links. The real files were not moved or copied.")
    lines.append("")

    lines.append("## Lanes")
    lines.append("")
    for lane in payload["lanes"]:
        title = lane["id"]
        lines.append(f"### {title} — {lane['owner']}")
        lines.append("")
        if lane["symlink"]:
            lines.append(f"- Studio path: `{lane['path']}` → `{lane['symlink']}`")
        else:
            lines.append(f"- Studio path: `{lane['path']}`")
        if lane["resolved"]:
            lines.append(f"- Resolves to: `{lane['resolved']}`")
        if lane.get("error"):
            lines.append(f"- Error: {lane['error']}")
            lines.append("")
            continue
        skipped = lane["skipped"]
        lines.append(
            f"- Scanned {lane['scanned']} entries"
            f" (skipped {skipped['dirs']} cache/import dirs, "
            f"{skipped['large_or_binary']} large or binary files)."
            + (" Walk was capped." if lane.get("truncated") else "")
        )
        if lane["top_entries"]:
            names = ", ".join(
                f"`{e['name']}`" + ("/" if str(e["kind"]).startswith("dir") or str(e["kind"]).startswith("symlink") and True and ("dir" in str(e["kind"]) or e["kind"].startswith("symlink")) else "")
                for e in lane["top_entries"][:30]
            )
            # Simpler top-entry list:
            shown = []
            for e in lane["top_entries"][:40]:
                mark = e["name"]
                if e["kind"] == "dir" or str(e["kind"]).startswith("symlink"):
                    mark += "/"
                shown.append(f"`{mark}`")
            lines.append("- Top of lane: " + ", ".join(shown))
        lines.append("")
        lines.append("Key files:")
        lines.append("")
        if lane["key_files"]:
            for item in lane["key_files"]:
                extra = f" ({human_size(item['size'])})" if item.get("large") else ""
                lines.append(f"- `{item['path']}`{extra}")
        else:
            lines.append("- (none listed)")
        lines.append("")
        lines.append(f"Recently changed (last {RECENT_DAYS} days, by mtime):")
        lines.append("")
        if lane["recent_files"]:
            for item in lane["recent_files"]:
                lines.append(
                    f"- `{item['path']}` — {item['mtime_label']}"
                    f" ({human_size(item['size'])})"
                )
        else:
            lines.append("- (none in the last 7 days, among scanned files)")
        lines.append("")

    lines.append("## Handoffs waiting")
    lines.append("")
    any_waiting = False
    for row in payload["handoffs"]:
        if not row["waiting"]:
            continue
        any_waiting = True
        lines.append(f"### {row['agent']}")
        lines.append("")
        for item in row["waiting"]:
            if item.get("symlink"):
                lines.append(f"- `{item['name']}` → `{item['symlink']}`")
            else:
                lines.append(f"- `{item['name']}`")
        if row.get("note"):
            lines.append("")
            lines.append("note.md:")
            lines.append("")
            lines.append("```")
            lines.append(row["note"])
            lines.append("```")
        lines.append("")
    if not any_waiting:
        lines.append("No waiting handoff items right now.")
        lines.append("")

    lines.append("## Board")
    lines.append("")
    board = payload.get("board") or ""
    if board.strip():
        # The board is already markdown; include it as a quoted block of the current text.
        lines.append("Contents of `BOARD.md` at render time:")
        lines.append("")
        for bline in board.splitlines():
            lines.append(bline)
        lines.append("")
    else:
        lines.append("`BOARD.md` was missing or empty.")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def json_ready(obj: Any) -> Any:
    return obj


def main() -> int:
    rendered_at = now_local()
    lanes_out: list[dict[str, Any]] = []
    for spec in LANES:
        lane_path = STUDIO_ROOT / spec["path"]
        info = walk_lane(lane_path)
        info["id"] = spec["id"]
        info["owner"] = spec["owner"]
        info["path"] = spec["path"]
        # Drop raw timestamps from the written JSON? Keep them plus labels for agents.
        lanes_out.append(info)

    handoffs = list_handoffs()
    board = read_board()
    payload: dict[str, Any] = {
        "rendered_at": fmt_time(rendered_at),
        "rendered_at_iso": rendered_at.isoformat(),
        "studio_root": str(STUDIO_ROOT),
        "rules": {
            "max_depth": MAX_DEPTH,
            "recent_days": RECENT_DAYS,
            "large_bytes": LARGE_BYTES,
            "skip_dirs": sorted(SKIP_DIR_NAMES),
        },
        "lanes": lanes_out,
        "handoffs": handoffs,
        "board": board,
    }

    md_path = STUDIO_ROOT / "STUDIO_INDEX.md"
    json_path = STUDIO_ROOT / "studio_index.json"
    md_path.write_text(render_markdown(payload), encoding="utf-8")
    # Make JSON a bit leaner: keep useful fields.
    json_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {md_path}")
    print(f"Wrote {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
