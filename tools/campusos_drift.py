#!/usr/bin/env python3
"""Read-only comparison of campus_os/ against the audited tools/campusos/.

Never writes, merges, or deletes anything in either tree. Reports overlapping
files, files only on one side, and content diffs as line counts (optional unified diff).

    python3 tools/campusos_drift.py
    python3 tools/campusos_drift.py --root /path/to/college-hacker-game --unified --json

Exit codes: 0 no drift, 1 drift found, 2 bad arguments or a root is missing.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence, Set

SKIP_DIRS = frozenset({"__pycache__", ".pytest_cache", ".git"})
SKIP_SUFFIXES = frozenset({".pyc", ".pyo"})
DEFAULT_LEFT = "campus_os"
DEFAULT_RIGHT = "tools/campusos"


@dataclass
class FileDiff:
    path: str
    identical: bool
    binary: bool
    left_bytes: int
    right_bytes: int
    left_lines: Optional[int] = None
    right_lines: Optional[int] = None
    added: Optional[int] = None      # lines present only in right (tools/campusos)
    removed: Optional[int] = None    # lines present only in left (campus_os)
    unified: Optional[str] = None


@dataclass
class DriftReport:
    left: str
    right: str
    only_left: List[str] = field(default_factory=list)
    only_right: List[str] = field(default_factory=list)
    overlap: List[str] = field(default_factory=list)
    identical: List[str] = field(default_factory=list)
    diffs: List[FileDiff] = field(default_factory=list)
    skipped: List[str] = field(default_factory=list)
    error: Optional[str] = None

    @property
    def has_drift(self) -> bool:
        return bool(self.only_left or self.only_right or self.diffs or self.error)


def _is_skipped_file(name: str) -> bool:
    return Path(name).suffix in SKIP_SUFFIXES


def list_rel_paths(root: Path) -> Set[str]:
    """Relative posix paths of files under root, skipping cache/pyc. Read-only."""
    out: Set[str] = set()
    if not root.is_dir():
        return out
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in SKIP_DIRS and not os.path.islink(Path(dirpath) / d)
        )
        for name in filenames:
            if _is_skipped_file(name):
                continue
            fp = Path(dirpath) / name
            if fp.is_symlink() or not fp.is_file():
                continue
            out.add(fp.relative_to(root).as_posix())
    return out


def _is_binary(data: bytes) -> bool:
    if b"\x00" in data:
        return True
    try:
        data.decode("utf-8")
        return False
    except UnicodeDecodeError:
        return True


def _split_lines(text: str) -> List[str]:
    if text == "":
        return []
    # keepends=False; splitlines handles \n and \r\n without a trailing empty after final newline
    return text.splitlines()


def compare_file(left: Path, right: Path, rel: str, unified: bool = False) -> FileDiff:
    left_b = left.read_bytes()
    right_b = right.read_bytes()
    if left_b == right_b:
        binary = _is_binary(left_b)
        lines = None if binary else len(_split_lines(left_b.decode("utf-8")))
        return FileDiff(rel, True, binary, len(left_b), len(right_b),
                        left_lines=lines, right_lines=lines, added=0, removed=0)
    if _is_binary(left_b) or _is_binary(right_b):
        return FileDiff(rel, False, True, len(left_b), len(right_b))
    left_t, right_t = left_b.decode("utf-8"), right_b.decode("utf-8")
    l_lines, r_lines = _split_lines(left_t), _split_lines(right_t)
    delta = list(difflib.unified_diff(l_lines, r_lines, fromfile=f"campus_os/{rel}",
                                      tofile=f"tools/campusos/{rel}", lineterm=""))
    added = sum(1 for ln in delta if ln.startswith("+") and not ln.startswith("+++"))
    removed = sum(1 for ln in delta if ln.startswith("-") and not ln.startswith("---"))
    return FileDiff(rel, False, False, len(left_b), len(right_b),
                    left_lines=len(l_lines), right_lines=len(r_lines),
                    added=added, removed=removed,
                    unified=("\n".join(delta) if unified else None))


def compare_trees(left: Path, right: Path, *, unified: bool = False,
                  left_label: str = DEFAULT_LEFT, right_label: str = DEFAULT_RIGHT) -> DriftReport:
    """Compare two directories. Read-only; never creates, writes, or deletes files."""
    report = DriftReport(left=left_label, right=right_label)
    if not left.is_dir() or not right.is_dir():
        missing = []
        if not left.is_dir():
            missing.append(f"left tree missing: {left}")
        if not right.is_dir():
            missing.append(f"right tree missing: {right}")
        report.error = "; ".join(missing)
        return report
    left_files = list_rel_paths(left)
    right_files = list_rel_paths(right)
    report.only_left = sorted(left_files - right_files)
    report.only_right = sorted(right_files - left_files)
    report.overlap = sorted(left_files & right_files)
    for rel in report.overlap:
        lp, rp = left / rel, right / rel
        diff = compare_file(lp, rp, rel, unified=unified)
        if diff.identical:
            report.identical.append(rel)
        else:
            report.diffs.append(diff)
    return report


def format_report(report: DriftReport, *, unified: bool = False) -> str:
    lines: List[str] = []
    A = lines.append
    A(f"Drift: {report.left}/  vs  {report.right}/  (read-only; neither tree was written)")
    if report.error:
        A(f"ERROR: {report.error}")
        return "\n".join(lines)
    A(f"overlap: {len(report.overlap)}  identical: {len(report.identical)}  "
      f"differ: {len(report.diffs)}  only in {report.left}: {len(report.only_left)}  "
      f"only in {report.right}: {len(report.only_right)}")
    if report.identical:
        A("")
        A("Identical overlap:")
        for p in report.identical:
            A(f"  = {p}")
    if report.diffs:
        A("")
        A("Content diffs (counts are lines added to / removed from the right-hand tree):")
        for d in report.diffs:
            if d.binary:
                A(f"  ≠ {d.path}  binary  {d.left_bytes} B vs {d.right_bytes} B")
            else:
                A(f"  ≠ {d.path}  {d.left_lines} → {d.right_lines} lines  "
                  f"+{d.added} -{d.removed}  ({d.left_bytes} B vs {d.right_bytes} B)")
                if unified and d.unified:
                    A(d.unified)
    if report.only_left:
        A("")
        A(f"Only in {report.left}/:")
        for p in report.only_left:
            A(f"  < {p}")
    if report.only_right:
        A("")
        A(f"Only in {report.right}/:")
        for p in report.only_right:
            A(f"  > {p}")
    if not report.has_drift:
        A("")
        A("No drift.")
    else:
        A("")
        A("Trees have drifted. This check does not merge or copy either side.")
        if Path(report.left).name == "campus_os" or report.left.endswith("campus_os"):
            A("Note: the sibling package defender/ (next to campus_os/) is not part of this compare; "
              "tools/campusos/defender.py is listed under 'only in tools/campusos' if present.")
    return "\n".join(lines)


def report_to_dict(report: DriftReport) -> dict:
    data = asdict(report)
    data["has_drift"] = report.has_drift
    return data


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="campusos_drift", description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=None, help="game root; left/right are resolved relative to it")
    ap.add_argument("--left", default=DEFAULT_LEFT)
    ap.add_argument("--right", default=DEFAULT_RIGHT)
    ap.add_argument("--unified", action="store_true", help="include unified diffs for text files")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve() if a.root else Path(__file__).resolve().parents[1]
    if a.root and not root.is_dir():
        print(f"campusos_drift: error: root not found: {root}", file=sys.stderr)
        return 2
    left = Path(a.left) if Path(a.left).is_absolute() else root / a.left
    right = Path(a.right) if Path(a.right).is_absolute() else root / a.right
    # labels stay as the requested relative names
    report = compare_trees(left, right, unified=a.unified, left_label=a.left, right_label=a.right)
    if a.json:
        print(json.dumps(report_to_dict(report), indent=2))
    else:
        print(format_report(report, unified=a.unified))
    if report.error:
        return 2
    return 1 if report.has_drift else 0


if __name__ == "__main__":
    sys.exit(main())
