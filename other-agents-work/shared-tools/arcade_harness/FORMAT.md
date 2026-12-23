# arcade_harness wire + file formats

All JSON is UTF-8, one object per line on the wire (NDJSON). Ticks are fixed 60 Hz (`dt = 1/60`).

## 1. `arcade-sim/1` (stdio, harness <-> sim process)

The harness launches `--sim-cmd "<argv>"` and talks over the child's stdin/stdout. Lines that are not JSON objects (engine
banners such as Godot's version line) are skipped. Every reply carries `"ok"`; failures are
`{"ok": false, "error": {"code": "...", "message": "..."}}`.

| op | request | reply (besides `ok`) |
|---|---|---|
| `hello` | `{"op":"hello"}` | `protocol: "arcade-sim/1"`, `cabinets: [ids]`, `engine` |
| `manifest` | `{"op":"manifest","cabinet":id}` | `manifest` (section 4) |
| `reset` | `{"op":"reset","cabinet":id,"seed":int,"tuning":{k:v}}` | state block; `bad_tuning` error for unknown keys |
| `step` | `{"op":"step","inputs":{name:bool},"frames":n}` (n 1..600, inputs held for all n) | state block; `events` = all events of the n ticks |
| `frame` | `{"op":"frame","variant":"A"}` | `png_b64` (optional op; capture of external sims) |
| `snapshot` | `{"op":"snapshot"}` | `snapshot` (any JSON; used for determinism debugging) |
| `bye` | `{"op":"bye"}` | process exits |

State block: `obs` (dict per the manifest's `obs_schema`), `events` (`[{tick, type, ...}]`), `done`, `score`,
`state_hash` (hex digest of the canonical sim state), `outcome` (once done: `win`, `hp`, `survival`, `ticks`,
`fail_reasons{reason:count}`).

The reference implementation is `arcadeh/server.py` (`arcade-test serve`).

## 2. Bridge (TCP 127.0.0.1 only)

`--bridge-port N` speaks to arcade_lab's `--arcade-bridge` (Godot, `wbt-agent/1`-shaped lines) or the game's AgentBridge:
requests `{"action": ..., "id": k, ...}`, replies `{"ok", "result", "obs": {"arcade": {...}, "screenshot_path"?}, "obs_hash", "step"}`.

| action | fields | used for |
|---|---|---|
| `arcade_list` | - | manifest summary (`id`, `inputs`, `tick_hz`, `tunables`, `obs_schema`, `targets`) |
| `arcade_start` | `cabinet, seed, tuning` | reset; `result.ignored_keys` non-empty -> bad tuning (exit 2) |
| `arcade_step` | `inputs, frames` | step n ticks; `obs.arcade = {active, tick, done, score, state_hash, sim: <observe()>, events, ...}` |
| `arcade_stop` | - | `result = {won, hearts, stats{hits_taken, whiffs, parries, perfect, ...}, tier, ticks}` -> outcome |
| `observe` | `screenshot: true` | rendered bridges only: renders the paused viewport, returns `obs.screenshot_path` |

`--bridge-launch "<argv with {port}>"` starts a fresh engine per worker (`{port}` = base port + worker index) and kills
its whole process group on close. Headless Godot tip: `override.cfg` with
`[application] run/low_processor_mode_sleep_usec=0` cuts a step round trip from ~6.9 ms to ~0.6 ms.

## 3. Bots and strides

A bot exposes `decide(obs) -> (inputs, frames)`. Cabinet policies (`arcadeh/policies.py`) cap strides (`MAX_STRIDE`) and
break them at planned press/release times and at strikes, and reconstruct tell onsets from `tell_progress` /
`time_to_strike`, so outcomes do not depend on the stride pattern (tested against Godot: identical `state_hash`).
Episode and bot seeds are `derive_seed(run_seed, "ep"|"bot", i)` (sha256, 31-bit) and shared across tiers (common
random numbers), so the ladder compares tiers on the same attack sequences.

## 4. Cabinet manifest (`cabinet.json` / `manifest` op)

Required: `id, title, version, seed_default, tick_hz (60), tunables {key: default}, inputs {name: description},
obs_schema {key: type}, score, targets`. Optional: `mechanic` (P5 pack file name), `targets.mechanic`.
Bridge manifests are summaries, so over a bridge only `id/inputs/tick_hz` are hard errors (lint the real folder with
`--cabinet-dir`). Folder lint (`--cabinet-dir`) also rejects global RNG in `sim.gd` (`randf()`, `randi()`, `randomize()`;
`rng.randf()` on a seeded RandomNumberGenerator is fine), wall-clock time, file/network I/O.

## 5. `frames.json` (`arcade-frames/1`)

```json
{"schema": "arcade-frames/1", "cabinet": "parry_pulse", "seed": 7, "bot": "PRO", "size": [480, 270],
 "sample_step_ticks": 2, "hud_regions": [[x0,y0,x1,y1]], "ignore_regions": [], "hud_fields": {"score": "how to read it"},
 "tell_strips": [{"episode": 0, "files": ["frames/tell_e00_0.png", "... 7 files"], "ticks": [..], "truth_index": 3,
                  "tell_boxes": null}],
 "hud": [{"file": "frames/hud_idle.png", "scale": 1.0, "truth": {"score": "000366"}, "text_box": [x0,y0,x1,y1]}],
 "impact": {"A": {"files": ["7 files"], "impact_index": 3, "hitstop_frames": 0},
            "B": {"...": "optional no-juice variant; without it V3 is energy-only"}},
 "frames": [{"file": "frames/start.png", "moment": "start|idle_hud|peak_action|hit|end_score"}],
 "frame_count": 31, "replay_identical": true}
```

Paths are relative to the folder holding frames.json. Budget: <= 200 frames, <= 10 vision calls per iteration.
Any engine can write this file and run `arcade-test rubric <dir>`.

## 6. Reports (`arcade-report/1`)

`report.json` (machine), `report.md` (human), `separation.png`, `sweeps.png`, and on P0-P3 pass
`tuning/<mechanic>.json` = `[{key, value, default, cabinet_id, run_id, seed_set, bot, confidence}]`.
Findings: `{gate: P0..P5, severity: fail|warn|info, title, detail, fix}`. Exit codes: `0` pass, `1` P0/P1 fail or a
>10-point win-rate regression vs `--baseline` (`--strict`: also P2/P3 fails), `2` bad input / sim error.
