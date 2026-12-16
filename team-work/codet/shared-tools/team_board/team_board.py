#!/usr/bin/env python3
"""team_board: safely read and update ONE owner's row in a markdown table.

Built for multi-agent boards such as ``college-hacker-game/docs/TEAM_BOARD.md``
where each bot may edit only its own row.  Guarantees:

* only the matched row changes; every other byte of the file is preserved
* the owner is matched exactly (case-insensitive, whitespace-trimmed) in the first column
* columns are addressed by header name, never by position
* a timestamped-letter backup is written next to the file before any change
* the write is atomic (temp file + ``os.replace``) and serialised with an advisory lock,
  so two agents updating the board at once cannot lose each other's edits

Library use::

    from team_board import update_row, read_row
    update_row("TEAM_BOARD.md", "Gamer Grok", {"Doing now": "v9 clip", "Next": "bench"})

CLI::

    team_board.py show --file F --owner "Gamer Grok" [--json]
    team_board.py set  --file F --owner "Gamer Grok" --col "Doing now=..." --col "Next=..." \
                       [--dry-run] [--no-backup] [--touch-last-updated]
    team_board.py list --file F
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import fcntl
import json
import os
import re
import string
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

_PIPE = re.compile(r"(?<!\\)\|")
_SEP_CELL = re.compile(r"^\s*:?-{3,}:?\s*$")


class BoardError(Exception):
    """Base class; ``exit_code`` is used by the CLI."""
    exit_code = 2


class ValidationError(BoardError):
    exit_code = 2


class NotFoundError(BoardError):
    exit_code = 3


class AmbiguousError(BoardError):
    exit_code = 3


@dataclass
class Table:
    header_idx: int          # index into lines of the header row
    first_row_idx: int       # first data row
    last_row_idx: int        # last data row (inclusive)
    headers: List[str]


def _split_row(line: str) -> List[str]:
    """Split a markdown table row into raw cells (outer pipes dropped, inner whitespace kept)."""
    s = line.rstrip("\n").rstrip("\r")
    stripped = s.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")) or len(stripped) < 2:
        raise ValidationError(f"not a table row: {line[:60]!r}")
    body = stripped[1:-1]
    return _PIPE.split(body)


def _is_row(line: str) -> bool:
    t = line.strip()
    return t.startswith("|") and t.endswith("|") and len(t) > 1


def find_tables(lines: Sequence[str]) -> List[Table]:
    tables: List[Table] = []
    i = 0
    while i < len(lines) - 1:
        if _is_row(lines[i]) and _is_row(lines[i + 1]):
            sep = _split_row(lines[i + 1])
            if sep and all(_SEP_CELL.match(c) for c in sep):
                headers = [c.strip() for c in _split_row(lines[i])]
                j = i + 2
                while j < len(lines) and _is_row(lines[j]):
                    j += 1
                tables.append(Table(i, i + 2, j - 1, headers))
                i = j
                continue
        i += 1
    return tables


def _norm(s: str) -> str:
    return " ".join(s.strip().lower().split())


def _locate(lines: Sequence[str], owner: str, table_index: Optional[int] = None,
            heading: Optional[str] = None) -> Tuple[Table, int]:
    if not owner or not owner.strip():
        raise ValidationError("owner must be a non-empty string")
    tables = find_tables(lines)
    if not tables:
        raise ValidationError("no markdown table found in file")
    if heading is not None:
        # restrict to the first table after a heading containing `heading`
        hidx = next((k for k, l in enumerate(lines) if l.lstrip().startswith("#") and _norm(heading) in _norm(l)), None)
        if hidx is None:
            raise NotFoundError(f"heading containing {heading!r} not found")
        tables = [t for t in tables if t.header_idx > hidx][:1]
        if not tables:
            raise NotFoundError(f"no table after heading {heading!r}")
    elif table_index is not None:
        if not 0 <= table_index < len(tables):
            raise ValidationError(f"table index {table_index} out of range (file has {len(tables)} tables)")
        tables = [tables[table_index]]
    hits: List[Tuple[Table, int]] = []
    for t in tables:
        for r in range(t.first_row_idx, t.last_row_idx + 1):
            cells = _split_row(lines[r])
            if cells and _norm(cells[0]) == _norm(owner):
                hits.append((t, r))
    if not hits:
        known = [c for t in tables for r in range(t.first_row_idx, t.last_row_idx + 1)
                 if (c := _split_row(lines[r])[0].strip())]
        raise NotFoundError(f"owner {owner!r} not found in first column; known owners: {', '.join(known) or '(none)'}")
    if len(hits) > 1:
        raise AmbiguousError(f"owner {owner!r} matches {len(hits)} rows; pass table_index or heading")
    return hits[0]


def _read_lines(path: Path) -> Tuple[List[str], str]:
    if not path.is_file():
        raise NotFoundError(f"file not found: {path}")
    text = path.read_bytes().decode("utf-8")  # no newline translation (keeps CRLF)
    return text.splitlines(keepends=True), text


def _clean_value(col: str, value: str) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"value for {col!r} must be a string")
    if "\n" in value or "\r" in value:
        raise ValidationError(f"value for {col!r} contains a newline; table cells are single-line")
    return _PIPE.sub(r"\\|", value.strip()) if "|" in value else value.strip()


def read_row(path, owner: str, **loc) -> Dict[str, str]:
    """Return ``{header: cell_text}`` for the owner's row."""
    p = Path(path)
    lines, _ = _read_lines(p)
    t, r = _locate(lines, owner, **loc)
    cells = [c.strip() for c in _split_row(lines[r])]
    if len(cells) != len(t.headers):
        raise ValidationError(f"row has {len(cells)} cells but table has {len(t.headers)} columns")
    return dict(zip(t.headers, cells))


def list_owners(path) -> List[str]:
    lines, _ = _read_lines(Path(path))
    out = []
    for t in find_tables(lines):
        for r in range(t.first_row_idx, t.last_row_idx + 1):
            out.append(_split_row(lines[r])[0].strip())
    return out


def render_update(text: str, owner: str, updates: Dict[str, str], *, table_index=None, heading=None) -> str:
    """Pure function: return new file text with only the owner's row changed."""
    if not updates:
        raise ValidationError("no columns to update")
    lines = text.splitlines(keepends=True)
    t, r = _locate(lines, owner, table_index=table_index, heading=heading)
    header_map = {_norm(h): k for k, h in enumerate(t.headers)}
    if _norm(t.headers[0]) in {_norm(c) for c in updates}:
        raise ValidationError(f"refusing to change the owner column {t.headers[0]!r}")
    raw = _split_row(lines[r])
    if len(raw) != len(t.headers):
        raise ValidationError(f"row has {len(raw)} cells but table has {len(t.headers)} columns; fix the table first")
    for col, val in updates.items():
        k = header_map.get(_norm(col))
        if k is None:
            raise ValidationError(f"unknown column {col!r}; columns are: {', '.join(t.headers)}")
        raw[k] = " " + _clean_value(col, val) + " "
    eol = "\r\n" if lines[r].endswith("\r\n") else ("\n" if lines[r].endswith("\n") else "")
    indent = lines[r][: len(lines[r]) - len(lines[r].lstrip())]
    lines[r] = indent + "|" + "|".join(raw) + "|" + eol
    return "".join(lines)


def _next_backup_path(path: Path, today: Optional[_dt.date] = None) -> Path:
    d = (today or _dt.date.today()).isoformat()
    base = path.with_name(f"{path.name}.bak-{d}")
    if not base.exists():
        return base
    for letter in string.ascii_lowercase:
        cand = path.with_name(f"{path.name}.bak-{d}{letter}")
        if not cand.exists():
            return cand
    raise BoardError("ran out of backup suffixes for today (a-z)")


@contextlib.contextmanager
def _locked(path: Path) -> Iterator[None]:
    lock = path.with_name(f".{path.name}.lock")
    with open(lock, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _touch_last_updated(text: str, now: Optional[_dt.datetime] = None) -> str:
    now = now or _dt.datetime.now()
    stamp = now.strftime("%a %b ") + str(now.day) + now.strftime(", %Y, ") + str(int(now.strftime("%I"))) + now.strftime(":%M %p") + " PT"
    new, n = re.subn(r"(?m)^Last updated:.*$", "Last updated: " + stamp, text, count=1)
    return new if n else text


def update_row(path, owner: str, updates: Dict[str, str], *, dry_run: bool = False,
               backup: bool = True, touch_last_updated: bool = False,
               table_index: Optional[int] = None, heading: Optional[str] = None) -> Dict[str, object]:
    """Update the owner's row. Returns ``{changed, backup, before, after}``.

    Raises ValidationError / NotFoundError / AmbiguousError (all BoardError).
    """
    p = Path(path)
    if not p.is_file():
        raise NotFoundError(f"file not found: {p}")
    with (contextlib.nullcontext() if dry_run else _locked(p)):
        _, text = _read_lines(p)
        before = read_row(p, owner, table_index=table_index, heading=heading)
        new_text = render_update(text, owner, updates, table_index=table_index, heading=heading)
        if touch_last_updated and new_text != text:
            new_text = _touch_last_updated(new_text)
        changed = new_text != text
        bpath = None
        if changed and not dry_run:
            if backup:
                bpath = _next_backup_path(p)
                bpath.write_bytes(text.encode("utf-8"))
            fd, tmp = tempfile.mkstemp(prefix=f".{p.name}.", dir=str(p.parent))
            try:
                with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new_text)
                    fh.flush()
                    os.fsync(fh.fileno())
                with contextlib.suppress(OSError):
                    os.chmod(tmp, p.stat().st_mode & 0o7777)
                os.replace(tmp, p)
            except BaseException:
                with contextlib.suppress(OSError):
                    os.unlink(tmp)
                raise
        lines = new_text.splitlines(keepends=True)
        t, r = _locate(lines, owner, table_index=table_index, heading=heading)
        after = dict(zip(t.headers, [c.strip() for c in _split_row(lines[r])]))
        return {"changed": changed, "backup": str(bpath) if bpath else None, "before": before, "after": after,
                "dry_run": dry_run}


def _parse_cols(items: Sequence[str]) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for it in items:
        if "=" not in it:
            raise ValidationError(f"--col expects 'Column=value', got {it!r}")
        k, v = it.split("=", 1)
        if not k.strip():
            raise ValidationError(f"--col has an empty column name: {it!r}")
        if k.strip() in out:
            raise ValidationError(f"column {k.strip()!r} given twice")
        out[k.strip()] = v
    return out


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="team_board", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp, owner=True):
        sp.add_argument("--file", required=True, help="markdown file containing the table")
        if owner:
            sp.add_argument("--owner", required=True, help="first-column value identifying the row, e.g. 'Gamer Grok'")
            sp.add_argument("--table-index", type=int, help="0-based table number if the file has several")
            sp.add_argument("--heading", help="use the first table after a heading containing this text")

    s = sub.add_parser("show", help="print the owner's row")
    common(s)
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("set", help="update columns of the owner's row")
    common(s)
    s.add_argument("--col", action="append", default=[], metavar="COLUMN=VALUE", help="repeatable")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--no-backup", action="store_true")
    s.add_argument("--touch-last-updated", action="store_true", help="refresh the 'Last updated:' line")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("list", help="list owners in all tables")
    common(s, owner=False)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "list":
            print("\n".join(list_owners(a.file)))
        elif a.cmd == "show":
            row = read_row(a.file, a.owner, table_index=a.table_index, heading=a.heading)
            if a.json:
                print(json.dumps(row, indent=2, ensure_ascii=False))
            else:
                for k, v in row.items():
                    print(f"{k}: {v}")
        else:
            res = update_row(a.file, a.owner, _parse_cols(a.col), dry_run=a.dry_run, backup=not a.no_backup,
                             touch_last_updated=a.touch_last_updated, table_index=a.table_index, heading=a.heading)
            if a.json:
                print(json.dumps(res, indent=2, ensure_ascii=False))
            else:
                verb = "would change" if a.dry_run else ("updated" if res["changed"] else "no change")
                print(f"{verb}: {a.owner}" + (f" (backup {res['backup']})" if res["backup"] else ""))
        return 0
    except BoardError as e:
        print(f"team_board: error: {e}", file=sys.stderr)
        return e.exit_code
    except OSError as e:
        print(f"team_board: I/O error: {e}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main())
