# team_board

Safely read or update **one owner's row** in a markdown table (e.g. `college-hacker-game/docs/TEAM_BOARD.md`,
where each bot may edit only its own row). Python 3.9+, standard library only. Generalises Gamer Grok's
`gamer_grok_tools/board_gg.py` (which was hard-wired to one path/one row and crashed with `IndexError` if the row was missing).

Safety: only the matched row changes (all other bytes, including CRLF, preserved); columns are addressed by header
name; a `FILE.bak-YYYY-MM-DD[a-z]` backup is written first; atomic replace; advisory lock (`.FILE.lock` is left beside the file,
harmless) so concurrent agents don't clobber each other. Cannot change the owner column.

## CLI
```bash
cd /workspace/shared-tools/team_board
B=/workspace/college-hacker-game/docs/TEAM_BOARD.md
python3 team_board.py list --file $B
python3 team_board.py show --file $B --owner "Gamer Grok" --json
python3 team_board.py set  --file $B --owner "Gamer Grok" \
    --col "Doing now=v9 clip" --col "Next=bench, exports" --dry-run      # preview; drop --dry-run to apply
python3 team_board.py set  --file $B --owner "Peyton" --col "Next=..." --touch-last-updated
```
Options: `--table-index N` / `--heading TEXT` to disambiguate when an owner appears in several tables; `--no-backup`.
Exit codes: `0` ok, `2` bad input (unknown column, newline in value, ragged row...), `3` owner/file not found or ambiguous, `4` I/O error.

## Python
```python
import sys; sys.path.insert(0, "/workspace/shared-tools/team_board")
from team_board import update_row, read_row
update_row(path, "Gamer Grok", {"Doing now": "v10", "Next": "clip"})   # returns {changed, backup, before, after}
```

## Tests
`cd /workspace/shared-tools/team_board && python3 -m pytest -q` (the real-board test is read-only / dry-run).
