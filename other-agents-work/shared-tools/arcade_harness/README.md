# arcade_harness: the Arcade Lab test harness

Headless, seeded testing for small arcade cabinets (spec: `college-hacker-game/studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` section 3).
It runs a bot skill ladder, captures paused frames, scores them on a 5-item vision rubric, and writes a P0-P5 promotion report
(Markdown + JSON + charts + a tuning pack). Pure Python 3.10+, needs `numpy` and `Pillow`, MIT licensed, 100% original code.

```
./arcade-test run --out reports/parry_pulse_ref/try1            # builtin reference sim, offline, ~1 min
./arcade-test run --bridge-port 18900 \
    --bridge-launch "$GODOT --headless --path arcade_lab -- --arcade-bridge --port {port}" \
    --cabinet-dir arcade_lab/cabinets/parry_pulse --jobs 4 --out reports/parry_pulse/try1     # real Godot cabinet
```

## What it does (spec section -> module)

| Spec | Harness | Module |
|---|---|---|
| 3.3 ArcadeSim contract (reset/step/observe/events/is_done/score/state_hash) | Python base class; stdio `arcade-sim/1`; TCP bridge for arcade_lab / AgentBridge | `sim.py`, `external.py`, `server.py` |
| 3.5 bot ladder | RANDOM, SPAMMER (10 Hz), NAIVE (fixed 400 ms), HUMAN-ISH (N(230,40) ms, 3% lapses), PRO (N(160,25) ms), ORACLE; seeded, common random numbers, Wilson CIs, parallel | `bots.py`, `ladder.py`, `policies.py`, `cabinets/*` |
| 3.5 paused-frame capture | tell strips (7 frames every 2 ticks, 10 strips), idle HUD at 1x and 0.5x phone size, impact strips A/B, hit, start/end, contact sheet, <= 200 frames | `capture.py` (builtin renderer or a rendered bridge) |
| 3.5 vision rubric V1-V5 | V1 tell readability, V2 HUD legibility, V3 juice/hit-stop, V4 color-blind contrast (script only), V5 clutter; pixel metrics always, a vision model optional (<= 10 calls), position-swapped A/B | `rubric.py`, `vision.py` |
| 3.6 lint | folder lint for `sim.gd` (global RNG, clock, I/O, network) + manifest validation | `lint.py` |
| 3.7 P0-P5 gates | P0 contract/determinism (3 fresh processes), P1 ladder bands + regression, P2 sweeps/cliffs/exploits, P3 rubric (>= 4/5 and V4), P4 human.md `Fun: yes|no`, P5 tuning pack | `gates.py`, `report.py`, `run.py` |

Additions marked [O] (ours, beyond the doc): motor timing noise with a Weber term on the reaction tiers (HUMAN-ISH sd 40 ms + 12% of
the wait, PRO 20 ms + 6%), exploit bots (SPAMMER and RANDOM must not out-score HUMAN-ISH), flat-sweep and top-fail-reason findings,
position-bias rejection in V3 (the juiced frame has to win from both screen sides).

## Cabinets

* `parry_pulse_ref`: a builtin Python reference sim + renderer (our own rules, not the game's). Used offline and in tests.
* `parry_pulse`: Gamer Grok's Godot cabinet in `arcade_lab/cabinets/parry_pulse/`. The harness only carries a policy for it
  (`cabinets/lab_parry_pulse.py`, written from its cabinet.json obs/inputs contract) and drives the real engine over the bridge.

New cabinet: add a policy module (`make_policy`, `sweeps`, `outcome`, `VIEW`, `hud_truth`) to `policies.py`.

## Commands

| Command | What |
|---|---|
| `arcade-test run --out DIR` | everything -> report.md/json, charts, frames, tuning pack. Exit 0 pass / 1 P0-P1 fail or regression / 2 bad input |
| `arcade-test ladder` | ladder only (table + JSON) |
| `arcade-test capture --out DIR` | paused frames + frames.json + contact sheet (builtin, or `--bridge-port` of a RENDERED bridge) |
| `arcade-test rubric DIR [--vision grok]` | V1-V5 on an existing frames.json |
| `arcade-test hash` | determinism trace hash (used for the 3 fresh-process check) |
| `arcade-test lint [--cabinet-dir D]` | lint |
| `arcade-test serve` | reference `arcade-sim/1` stdio server |
| `arcade-test providers` | vision presets and whether their key env var is set (never prints values) |

Common options: `--seed`, `--episodes` (500 for promotion), `--sweep-episodes`, `--tuning k=v` / `--tuning-json` / `--tuning-file`,
`--baseline old/report.json`, `--human human.md`, `--strict`, `--jobs`, `--frames DIR`, `--no-capture`, `--no-sweeps`.

Real engine frames: add `--capture-bridge-port P --capture-bridge-launch "xvfb-run -a -s '-screen 0 1280x720x24' $GODOT --rendering-driver opengl3 --path arcade_lab -- --arcade-bridge --port {port}"`.

## Vision backends

`--vision offline` (default: pixel metrics only), `mock` (tests), or an OpenAI-compatible chat endpoint:
`grok` (`XAI_API_KEY`), `hf` (`HF_TOKEN`), `openrouter`, `together`, `fireworks`, `groq`, `local` (`--vision-base-url`).
Keys are read from env only, never printed, logged or written; errors are scrubbed. `--rubric-policy both` (default) needs model and
metric to agree; `metric` uses the pixel metrics alone.

## Formats

See [FORMAT.md](FORMAT.md): `arcade-sim/1` ops, bridge actions, frames.json, report.json, the tuning pack, and exit codes.

## Tests

`python3 -m pytest -q tests` (one test also drives the real Godot bridge when the engine and the arcade_lab snapshot are present,
otherwise it is skipped). Example output: `examples/vertical-slice/` (builtin) and `examples/vertical-slice/arcade-lab-godot/` (Godot).

## License

MIT, see [LICENSE](LICENSE).
