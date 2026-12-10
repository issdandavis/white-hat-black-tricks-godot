# Testing Hollis* (harness usage)

Harness: `/workspace/shared-tools/character_harness` (README there). Nothing here edits `godot_slice`.

```bash
H=/workspace/shared-tools/character_harness
P=/workspace/college-hacker-game/studio/handoff/gamer-grok/hollis

$H/chartest validate $P                           # layout, licence, names vs the game, overlay vs town_data.gd SPOTS, definition
$H/chartest run $P --seeds 7 --days 3             # quick (about 10 s)
$H/chartest run $P                                # full: seeds 1,7,42 x 7 days x core+full + bridge probes (about 45 s)
$H/chartest run $P --godot -v --md /tmp/h.md      # + headless Godot parity of the GDScript brain (skips if Godot is busy)
$H/chartest bridge-serve $P --port 8765           # adapter speaking wbt-agent/1 on 127.0.0.1 (for a client / AI player)
$H/chartest export $P --out /tmp/wire             # regenerate wire_in/data after editing the package

cd /workspace/college-hacker-game
python3 -m pytest -q studio/handoff/gamer-grok/hollis/tests                 # 29 tests, ~1 min
HOLLIS_SEEDS=7 python3 -m pytest -q studio/handoff/gamer-grok/hollis/tests  # one seed, ~30 s
HOLLIS_GODOT=1 python3 -m pytest -q studio/handoff/gamer-grok/hollis/tests -k godot
HOLLIS_BRIDGE_PORT=8765 python3 -m pytest -q studio/handoff/gamer-grok/hollis/tests -k live   # against the REAL bridge once wired in
```
Exit codes: 0 pass, 1 checks failed, 2 bad input. `tests/last_run.md` / `last_run.json` = the last full run (315/315, incl. Godot parity).

Editing: change `npc/hollis.json`, `world/overlay.json` or `tests/spec.json`, re-run `chartest run`, then re-export `wire_in/`.
Back up before editing (`.bak-2026-12-09`).
